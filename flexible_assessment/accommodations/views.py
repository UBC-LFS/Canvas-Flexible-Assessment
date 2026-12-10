from django.shortcuts import render
from django.urls import reverse
from django.http import (
    HttpResponse,
    HttpResponseForbidden,
    HttpResponseRedirect,
    JsonResponse,
)
from django.shortcuts import redirect
from django.utils.safestring import mark_safe
from django.utils.html import format_html, format_html_join
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.conf import settings

import flexible_assessment.class_views as views
import flexible_assessment.models as models
import flexible_assessment.utils as utils

from flexible_assessment.models import Course

import pypdf
import io
import re
import json
import logging
import csv
import io

from accommodations.canvas_api import AccommodationsCanvas

logger = logging.getLogger(__name__)


class AccommodationsHome(views.AccommodationsListView):
    template_name = "accommodations/accommodations_home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        accommodations = self.request.session.get("accommodations", [])
        context["accommodations"] = accommodations
        context["accommodations_json"] = mark_safe(
            json.dumps(accommodations)
        )  # pass to template as json for javascript to use
        context["course"] = Course.objects.get(pk=self.kwargs["course_id"])

        # pass autocomplete data (list of student numbers and names)
        autocomplete_data = self.request.session.get("autocomplete_data", [])
        context["autocomplete_data"] = mark_safe(json.dumps(autocomplete_data))
        return context

    def get(self, request, *args, **kwargs):

        # pass autocomplete data (list of student numbers and names)
        students = self.get_queryset()
        autocomplete_data = list(
            f"{s.display_name} ({str(s.login_id)})" for s in students
        )
        request.session["autocomplete_data"] = autocomplete_data

        response = super().get(request, *args, **kwargs)
        # if redirected, update students in database
        login_redirect = request.GET.get("login_redirect")
        if login_redirect:
            course = self.get_context_data().get("course", "")
            utils.update_students(request, course)
        return response

    def post(self, request, *args, **kwargs):
        course_id = self.kwargs["course_id"]

        # Load valid student data from DB
        students = self.get_queryset()
        valid_student_ids = set(s.login_id for s in students)
        login_id_to_user_id = {s.login_id: s.user_id for s in students}

        student_strings = request.POST.getlist("student")
        additional_infos = request.POST.getlist("additional_info")
        multipliers = request.POST.getlist("multiplier")

        if not student_strings or not multipliers or not additional_infos:
            messages.error(request, "No accommodations entered.")
            return redirect("accommodations:accommodations_home", course_id)

        if len(student_strings) != len(multipliers) or len(multipliers) != len(
            additional_infos
        ):
            messages.error(
                request,
                "Number of student numbers does not equal number of multipliers.",
            )
            return redirect("accommodations:accommodations_home", course_id)

        seen_ids = set()
        accommodations = []
        errors = []

        for student_string, mult, additional_info in zip(
            student_strings, multipliers, additional_infos
        ):
            match = re.search(r"\(([A-Za-z0-9]{8})\)$", student_string.strip())
            if not match:
                errors.append(f"Invalid student number format: {student_string}")
            else:
                sn = match.group(1)
                if len(sn) != 8:
                    errors.append(f"Invalid student number format: {sn}")
                elif sn not in valid_student_ids:
                    errors.append(f"Student not found in course: {sn}")
                elif mult not in {
                    "4.0",
                    "3.5",
                    "3.0",
                    "2.5",
                    "2.0",
                    "1.75",
                    "1.5",
                    "1.25",
                }:
                    errors.append(f"Invalid multiplier '{mult}' for student {sn}")
                elif sn in seen_ids:
                    errors.append(f"Duplicate entry for student: {sn}")
                else:
                    accommodations.append(
                        (
                            sn,
                            mult,
                            login_id_to_user_id[sn],
                            student_string,
                            additional_info,
                        )
                    )
                    seen_ids.add(sn)

        if errors:
            for error in errors:
                messages.error(request, error)
            return redirect("accommodations:accommodations_home", course_id)

        request.session["accommodations"] = accommodations

        course = models.Course.objects.get(pk=course_id)
        logger.info(
            f"Instructor uploaded accommodations for {len(accommodations)} students",
            extra={"course": str(course), "user": request.session["display_name"]},
        )

        return HttpResponseRedirect(
            reverse(
                "accommodations:accommodations_quizzes", kwargs={"course_id": course_id}
            )
        )


def load_preset_csv(request, course_id):
    preset_path = settings.TEAMSHARE_FOLDER
    course = Course.objects.get(pk=course_id)
    log_extra = {
        "course": str(course),
        "user": request.session.get("display_name", "Unknown"),
    }

    # logger.info(f"load_preset_csv: Attempting to load preset CSV from {preset_path}", extra=log_extra)
    try:
        with open(preset_path, "rb") as file:
            # logger.info(f"load_preset_csv: Successfully opened {preset_path}", extra=log_extra)
            return parse_csv([file], request, course_id)
    except FileNotFoundError:
        # logger.error(f"load_preset_csv: File not found at {preset_path}", extra=log_extra)
        return JsonResponse(
            {"results": [], "error": f"Preset file not found at {preset_path}"},
            status=404,
        )
    except Exception as e:
        # logger.error(f"load_preset_csv: Error opening file {preset_path}: {e}", extra=log_extra)
        return JsonResponse(
            {"results": [], "error": f"Error opening file: {str(e)}"}, status=500
        )


@require_POST
def upload_csv(request, course_id):
    uploaded_files = request.FILES.getlist("csv_file")
    return parse_csv(uploaded_files, request, course_id)


def process_csv(file):
    # Read file into memory
    csv_bytes = file.read()
    if not file.name.lower().endswith(".csv"):
        raise Exception(f"{file.name} is not a CSV file.")
    # Try different encodings
    csv_text = None
    encodings_to_try = ["utf-8", "utf-8-sig", "windows-1252", "iso-8859-1", "cp1252"]
    for encoding in encodings_to_try:
        try:
            csv_text = csv_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if csv_text is None:
        raise Exception("Failed to decode csv. Invalid encoding format.")
    # Load multiplier headers
    return csv.DictReader(io.StringIO(csv_text))


def parse_csv(uploaded_files, request, course_id):
    view_instance = AccommodationsHome()
    view_instance.request = request
    view_instance.kwargs = {"course_id": course_id}
    students = view_instance.get_queryset()
    valid_student_ids = set(s.login_id for s in students)

    course = Course.objects.get(pk=course_id)
    log_extra = {
        "course": str(course),
        "user": request.session.get("display_name", "Unknown"),
    }

    # logger.info(f"parse_csv: Found {len(valid_student_ids)} students in course {course_id}. Data: {list(valid_student_ids)}", extra=log_extra)
    parsed_data = []

    for f in uploaded_files:
        try:
            csv_reader = process_csv(f)
            # if hasattr(csv_reader, 'fieldnames'):
            #     logger.info(f"parse_csv: CSV Headers: {csv_reader.fieldnames}", extra=log_extra)

            multiplier_names = ["4", "3.5", "3", "2.5", "2", "1.75", "1.5", "1.25"]

            for row in csv_reader:
                student_number = row.get("student_no", "").strip()
                if student_number not in valid_student_ids:
                    continue
                print(student_number)
                lastname = row.get("lastname", "").strip()
                print("last:" + lastname)
                firstname = row.get("firstname", "").strip()
                print("first:" + firstname)
                middlename = row.get("middlename", "").strip()
                print("middle:" + middlename)

                final_multiplier = None
                # Get only all-exams multipliers
                for multiplier in multiplier_names:
                    field_name = "Extended time (" + multiplier + "x) for all exams"
                    if row.get(field_name, "").strip() == "True":
                        final_multiplier = multiplier
                        break

                if not final_multiplier:
                    # logger.info(f"parse_csv: Student {student_number} found but no multiplier matched for all exams. Skipping.", extra=log_extra)
                    continue

                essay_multiplier = ""
                mc_multiplier = ""
                short_multiplier = ""
                fine_multiplier = ""
                for multiplier in multiplier_names:
                    essay_field = "Extended time (" + multiplier + "x)/essay format"
                    mc_field = (
                        "Extended time (" + multiplier + "x)/multiple choice format"
                    )
                    short_answer = (
                        "Extended time (" + multiplier + "x)/short answer format"
                    )
                    if row.get(essay_field, "") == "TRUE" and essay_multiplier == "":
                        essay_multiplier = multiplier
                    if row.get(mc_field, "") == "TRUE" and mc_multiplier == "":
                        mc_multiplier = multiplier
                    if row.get(short_answer, "") == "TRUE" and short_multiplier == "":
                        mc_multiplier = multiplier
                if (
                    row.get(
                        "Extended time (3x) for exams involving fine manipulations", ""
                    )
                    == "TRUE"
                ):
                    fine_multiplier = "3"

                if "." not in final_multiplier:
                    final_multiplier = final_multiplier + ".0"

                notes = ""
                if "exam" in row.get("If other, please specify").lower():
                    notes = row.get("If other, please specify")

                additional_info = (
                    essay_multiplier,
                    mc_multiplier,
                    short_multiplier,
                    fine_multiplier,
                    notes,
                )
                parsed_data.append(
                    (
                        student_number,
                        final_multiplier,
                        f"{firstname + ' ' + lastname + ' ' + middlename}",
                        additional_info,
                    )
                )
        except Exception as e:
            parsed_data.append(
                ("error", f"{f.name} failed to process: {str(e)}", "name")
            )

    parsed_data = sorted(parsed_data, key=lambda tup: tup[2])

    return JsonResponse({"results": parsed_data})


@require_POST
def upload_pdfs(request, course_id):
    uploaded_files = request.FILES.getlist("pdf_files")
    parsed_data = []

    for f in uploaded_files:
        try:
            # Read file into memory
            pdf_bytes = f.read()

            if not (f.name.lower().endswith(".pdf") and pdf_bytes.startswith(b"%PDF")):
                parsed_data.append(("error", f"{f.name} is not a PDF."))
                continue

            # Load the PDF from bytes
            reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))

            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""

            # Match 8-digit student number
            student_number_match = re.search(r"\b\d{8}\b", text)
            # Match student name, found in PDF after "Student: "
            student_name_match = re.search(r"Student:\s*(.*?)\s*Term:", text)
            if not student_name_match:
                student_name_match = re.search(r"Students:\s*(\S+\s+\S+)", text)
            # Match multiplier (1.25x, 1.5x, 2x, etc.)
            multiplier_match = re.search(
                r"\b(1\.25|1\.5|2(?:\.0)?)x\b", text, re.IGNORECASE
            )

            student_number = (
                student_number_match.group() if student_number_match else None
            )
            student_name = student_name_match.group(1) if student_name_match else None

            multiplier = multiplier_match.group(1) if multiplier_match else None

            if multiplier == "2":
                multiplier = "2.0"

            if student_number and multiplier and student_name:
                parsed_data.append(
                    (
                        student_number,
                        multiplier,
                        student_name,
                    )
                )
            elif student_number and multiplier:
                parsed_data.append(
                    (
                        student_number,
                        multiplier,
                        "",
                        "",
                    )
                )
            else:
                parsed_data.append(
                    ("error", f"{f.name} is missing student or multiplier.")
                )

        except Exception as e:
            parsed_data.append(("error", f"{f.name} failed to process: {str(e)}"))

    parsed_data = sorted(parsed_data, key=lambda tup: tup[2])

    return JsonResponse({"results": parsed_data})


class AccommodationsQuizzes(views.AccommodationsListView):
    template_name = "accommodations/accommodations_quizzes.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        accommodations = self.request.session.get("accommodations", [])
        quizzes = self.request.session.get("quizzes", [])
        unavailable_quizzes = self.request.session.get("unavailable_quizzes", [])
        has_quiz_with_start_end = self.request.session.get(
            "has_quiz_with_start_end", False
        )
        context["accommodations"] = accommodations
        context["quizzes"] = quizzes
        context["unavailable_quizzes"] = unavailable_quizzes
        context["course"] = Course.objects.get(pk=self.kwargs["course_id"])
        context["has_quiz_with_start_end"] = has_quiz_with_start_end

        context["add_quizzes_link"] = (
            settings.CANVAS_DOMAIN
            + "courses/"
            + str(self.kwargs["course_id"])
            + "/quizzes"
        )
        return context

    def get(self, request, *args, **kwargs):
        # should require that accommodations exist in context data - if not, redirect back to home
        course_id = self.kwargs["course_id"]
        accommodations = request.session.get("accommodations", None)

        # if redirected, update students in database
        login_redirect = request.GET.get("login_redirect")
        if login_redirect:
            course = self.get_context_data().get("course", "")
            utils.update_students(request, course)

        if accommodations == None or accommodations == []:
            messages.error(
                request,
                "Please set student accommodations before trying to access the quiz page.",
            )
            return HttpResponseRedirect(
                reverse(
                    "accommodations:accommodations_home",
                    kwargs={"course_id": course_id},
                )
            )

        canvas = AccommodationsCanvas(request)
        quiz_list, unavailable_quiz_list = canvas.get_quiz_data(course_id)

        # use this to check whether or not to display "Extend Before/After" and "Add Buffer" columns
        has_quiz_with_start_end = False
        for quiz in quiz_list:
            if quiz["unlock_at_readable"] != None and quiz["lock_at_readable"] != None:
                has_quiz_with_start_end = True
                break

        request.session["has_quiz_with_start_end"] = has_quiz_with_start_end
        request.session["quizzes"] = quiz_list
        request.session["unavailable_quizzes"] = unavailable_quiz_list

        response = super().get(request, *args, **kwargs)

        return response

    def post(self, request, *args, **kwargs):
        course_id = self.kwargs["course_id"]
        quiz_list = request.session["quizzes"]
        selected_quiz_ids = request.POST.getlist("selected_quizzes")
        selected_buffer_ids = request.POST.getlist("selected_buffers")
        # selected_quizzes = list(
        #    filter(lambda quiz: str(quiz["id"]) in selected_quiz_ids, quiz_list)
        # )

        selected_quizzes = []

        for quiz in quiz_list:
            quiz_id = quiz["id"]
            if str(quiz_id) in selected_quiz_ids:
                add_time_key = f"add_time_{quiz_id}"
                add_time_value = request.POST.get(add_time_key, "N/A")
                quiz["add_time_after"] = True if add_time_value == "after" else False
                if str(quiz_id) in selected_buffer_ids:
                    quiz["add_buffer"] = True
                else:
                    quiz["add_buffer"] = False
                selected_quizzes.append(quiz)

        if len(selected_quizzes) == 0:
            messages.error(
                request,
                "No quizzes selected - please select at least one quiz before submitting.",
            )
            return HttpResponseRedirect(
                reverse(
                    "accommodations:accommodations_quizzes",
                    kwargs={"course_id": course_id},
                )
            )

        request.session["selected_quizzes"] = selected_quizzes

        course = models.Course.objects.get(pk=course_id)
        logger.info(
            f"Instructor selected {len(selected_quizzes)} quizzes to apply accommodations for",
            extra={"course": str(course), "user": request.session["display_name"]},
        )

        return HttpResponseRedirect(
            reverse(
                "accommodations:accommodations_confirm", kwargs={"course_id": course_id}
            )
        )


class AccommodationsConfirm(views.AccommodationsListView):
    template_name = "accommodations/accommodations_confirm.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        multiplier_student_groups = self.request.session.get(
            "multiplier_student_groups", []
        )
        multiplier_quiz_groups = self.request.session.get("multiplier_quiz_groups", {})
        selected_quizzes = self.request.session.get("selected_quizzes", [])
        existing_accommodations = self.request.session.get(
            "existing_accommodations", []
        )

        context["multiplier_student_groups"] = multiplier_student_groups
        context["multiplier_quiz_groups"] = multiplier_quiz_groups
        context["existing_accommodations"] = existing_accommodations
        context["selected_quizzes"] = selected_quizzes
        context["course"] = Course.objects.get(pk=self.kwargs["course_id"])

        show_warning = False
        columns_populated = [False] * 5
        processed_groups = []

        for multiplier, students in multiplier_student_groups:
            processed_students = []
            for student in students:
                student_id, student_name, user_id, additional_info = student
                parts = [""] * 5
                if isinstance(additional_info, str):
                    split_parts = additional_info.split("^")
                    for i in range(min(5, len(split_parts))):
                        if split_parts[i]:
                            parts[i] = split_parts[i]
                            columns_populated[i] = True
                            show_warning = True
                processed_students.append(
                    {
                        "id": student_id,
                        "name": student_name,
                        "multiplier": multiplier,
                        "parts": parts,
                    }
                )
            processed_groups.append(
                {
                    "multiplier": multiplier,
                    "students": processed_students,
                }
            )

        context["show_warning"] = show_warning
        context["columns_populated"] = columns_populated
        context["processed_groups"] = processed_groups
        # hide the "Existing Accommodations" table for now and override by default - may bring this back later
        context["include_existing_acommodations"] = True
        return context

    def get(self, request, *args, **kwargs):
        # should require that accommodations, selected quizzes exist in context data - if not, redirect back to home
        course_id = self.kwargs["course_id"]
        accommodations = request.session.get("accommodations", None)
        selected_quizzes = request.session.get("selected_quizzes", None)

        # if redirected, update students in database
        login_redirect = request.GET.get("login_redirect")
        if login_redirect:
            course = self.get_context_data().get("course", "")
            utils.update_students(request, course)

        if accommodations == None or accommodations == []:
            messages.error(
                request,
                "Please set student accommodations before trying to access the submission page.",
            )
            return HttpResponseRedirect(
                reverse(
                    "accommodations:accommodations_home",
                    kwargs={"course_id": course_id},
                )
            )
        elif selected_quizzes == None or selected_quizzes == []:
            messages.error(
                request,
                "Please select at least one quiz before trying to access the submission page.",
            )
            return HttpResponseRedirect(
                reverse(
                    "accommodations:accommodations_quizzes",
                    kwargs={"course_id": course_id},
                )
            )

        students = self.get_queryset()
        canvas = AccommodationsCanvas(request)

        multiplier_student_groups = canvas.get_multiplier_student_groups(
            accommodations, students
        )

        multiplier_quiz_groups = canvas.get_multiplier_quiz_groups(selected_quizzes)

        existing_accommodations = canvas.get_existing_accommodations(
            accommodations, students, multiplier_quiz_groups, course_id
        )

        request.session["multiplier_student_groups"] = multiplier_student_groups
        request.session["multiplier_quiz_groups"] = multiplier_quiz_groups
        request.session["existing_accommodations"] = existing_accommodations

        response = super().get(request, *args, **kwargs)

        return response

    def post(self, request, *args, **kwargs):
        course_id = self.kwargs["course_id"]
        multiplier_student_groups = request.session["multiplier_student_groups"]
        multiplier_quiz_groups = request.session["multiplier_quiz_groups"]
        existing_accommodations = request.session["existing_accommodations"]

        choice = request.POST.get("choice", None)
        should_override = False
        if choice == "override":
            should_override = True

        canvas = AccommodationsCanvas(request)
        multiplier_quiz_groups_results, time_extension_status = (
            canvas.add_time_extensions(
                multiplier_student_groups, multiplier_quiz_groups, course_id
            )
        )
        logger.info("Quiz group results after time extension:" + str(multiplier_quiz_groups_results), 
                    extra={"course": course_id, "user": request.session["display_name"]})
        multiplier_quiz_groups_results, availabilities_status = (
            canvas.add_availabilities(
                multiplier_student_groups,
                multiplier_quiz_groups_results,
                existing_accommodations,
                should_override,
                course_id,
            )
        )

        logger.info("Quiz group results after avail extension:" + str(multiplier_quiz_groups_results), 
                    extra={"course": course_id, "user": request.session["display_name"]})

        if time_extension_status is False:
            needs_moderation = [
                q
                for q in {
                    q["id"]: q
                    for quizzes in multiplier_quiz_groups_results.values()
                    for q in quizzes
                    if q.get("time_limit_status") == "new_quiz_moderation_bug"
                }.values()
            ]
            if needs_moderation:
                quizzes = format_html_join(
                    "",
                    '<li>{}</li>',
                    ((q["title"],) for q in needs_moderation),
                )
                messages.error(
                    request,
                    format_html(
                        "A known issue was encountered while extending time limits for the following quizzes:"
                        '<ul class="mt-2 mb-1">{}</ul>'
                        "Please <strong>click the button below</strong> to open Canvas and reload the quizzes.<br>"
                        '<a href="{}" target="_blank" rel="noopener" id="canvas-fix-btn" '
                        'data-retry-url="{}" class="btn btn-sm btn-secondary"><i class ="bi bi-tools"></i> Fix</a>'
                        '<span id="canvas-fix-status" class="ms-2"></span>',
                        quizzes, 
                        needs_moderation[0]["moderation_url"],
                        reverse("accommodations:retry_moderation", kwargs={"course_id": course_id})
                    ),
                )
            else:
                messages.error(
                    request,
                    "Errors were encountered when extending time limits."
                )
        if availabilities_status is False:
            messages.error(
                request,
                "Errors were encountered when extending end dates.",
            )
        if time_extension_status and availabilities_status:
            messages.success(
                request,
                "All accommodations applied successfully.",
            )

        request.session["multiplier_quiz_groups_results"] = (
            multiplier_quiz_groups_results
        )

        course = models.Course.objects.get(pk=course_id)
        log_string = "Tried to apply all accommodations - Status: "
        if time_extension_status and availabilities_status:
            log_string += "Success"
        elif time_extension_status is False and availabilities_status is False:
            log_string += "Errors with extending time limits and end dates"
        elif time_extension_status is False:
            log_string += "Errors with extending time limits"
        else:
            log_string += "Errors with extending end dates"

        logger.info(
            log_string,
            extra={"course": str(course), "user": request.session["display_name"]},
        )

        return HttpResponseRedirect(
            reverse(
                "accommodations:accommodations_summary", kwargs={"course_id": course_id}
            )
        )

@require_POST
def retry_moderation(request, course_id):
    student_groups = request.session.get("multiplier_student_groups")
    results = request.session.get("multiplier_quiz_groups_results")
    if not student_groups or not results:
        return JsonResponse({"ok": False, "error": "Session expired"}, status=400)

    to_retry = {
        multiplier: [
            q for q in quizzes
            if q.get("time_limit_status") == "new_quiz_moderation_bug"
        ]
        for multiplier, quizzes in results.items()
    }

    # Retry time extensions on the backend and merge
    canvas = AccommodationsCanvas(request)
    retried, _ =canvas.add_time_extensions(student_groups, to_retry, course_id)
    for multiplier, retried_quizzes in retried.items():
        updated = {q["id"]: q for q in retried_quizzes}
        results[multiplier] = [updated.get(q["id"], q) for q in results[multiplier]]

    # Check newly returned quizzes
    all_ok = all(
        q.get("time_limit_status") in ("success", "N/A")
        for quizzes in results.values()
        for q in quizzes
    )

    request.session["multiplier_quiz_groups_results"] = results
    request.session.modified = True

    if all_ok:
        messages.success(request, "Time limit extensions applied successfully.")
    return JsonResponse({"ok": all_ok})

class AccommodationsSummary(views.AccommodationsListView):
    template_name = "accommodations/accommodations_summary.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        multiplier_student_groups = self.request.session.get(
            "multiplier_student_groups", []
        )
        multiplier_quiz_groups_results = self.request.session.get(
            "multiplier_quiz_groups_results", {}
        )
        selected_quizzes = self.request.session.get("selected_quizzes", [])

        context["multiplier_student_groups"] = multiplier_student_groups
        context["multiplier_quiz_groups_results"] = multiplier_quiz_groups_results
        context["selected_quizzes"] = selected_quizzes
        context["course"] = Course.objects.get(pk=self.kwargs["course_id"])
        return context

    def get(self, request, *args, **kwargs):
        # should require that accommodations, selected quizzes exist in context data - if not, redirect back to home
        course_id = self.kwargs["course_id"]
        multiplier_quiz_groups_results = request.session.get(
            "multiplier_quiz_groups_results", None
        )

        # if redirected, update students in database
        login_redirect = request.GET.get("login_redirect")
        if login_redirect:
            course = self.get_context_data().get("course", "")
            utils.update_students(request, course)

        if (
            multiplier_quiz_groups_results == None
            or multiplier_quiz_groups_results == {}
        ):
            messages.error(
                request,
                "You can only access the summary page after confirming and submitting accommodations.",
            )
            return HttpResponseRedirect(
                reverse(
                    "accommodations:accommodations_home",
                    kwargs={"course_id": course_id},
                )
            )

        response = super().get(request, *args, **kwargs)

        return response

    def post(self, request, *args, **kwargs):
        # post should clear session data
        course_id = self.kwargs["course_id"]
        login_data = [
            "user_id",
            "login_id",
            "display_name",
            "_auth_user_id",
            "_auth_user_backend",
            "_auth_user_hash",
        ]  # keep these fields so user remains logged in
        for key in list(
            request.session.keys()
        ):  # cast as list since modifying size of iterator breaks
            if key not in login_data:
                del request.session[key]
        return HttpResponseRedirect(
            reverse(
                "accommodations:accommodations_home", kwargs={"course_id": course_id}
            )
        )
