# Flexible Assessment Manual Testing 
_Last updated Nov 24 2026_

## Home
### New Course
- [ ] Ensure Welcome container is displayed
    - [ ] Click on the [About](https://github.com/UBC-LFS/Canvas-Flexible-Assessment/wiki/Instructor-Guide) link to test correct linkage.
    - [ ] Check spelling in the container
- [ ] Ensure Instructions container is displayed
    - [ ] Check all **three** steps are displayed.
    - [ ] Check that the email [it@landfood.ubc.ca](mailto:it@landfood.ubc.ca) is correct and linked
    - [ ] Check that the footnote citing [Rideout (2018)](https://www.tandfonline.com/doi/full/10.1080/02602938.2017.1294144) is correct and linked.
    - [ ] Check spelling in the container
- [ ] Ensure toolbar is displaying the correct course name and user name
- [ ] Ensure the toolbar **only** shows `Home` and `Assessments` tabs above `About` and `Help`

### Created Course
- [ ] Ensure Response Rate and Allocation Difference containers are displayed and showing correct data.
- [ ] Ensure Assessment Allocations container is displayed with 3 filters.
- [ ] Ensure WElcome and Instructions container continue to be displayed below.

## Assessments
### New Course
- [ ] Ensure Welcome Instructions container is displayed
    - [ ] Ensure the text box contains the message:
    - > Welcome to Flexible Assessment, the system that allows students to decide how their final grades will be weighted. Please enter your desired weights in the fields below, agree to the terms, and click Submit.
    - [ ] Click on the text box to modify the welcome instructions. Ensure they are modifiable and persistent throughout reloading the form.
- [ ] Ensure the Assessments container is displayed
    - [ ] Click the `Show Instructions` to open the assessment instructions.
        - [ ] Ensure the instructions appear, and close instructions using `Hide Instructions`
- [ ] Add three Assessments using the `+Assessment` button and use the following data

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 10 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |

- [ ] Select both Hide Assignment Group Weights in Canvas and Hide Subtotal grades for Assignment Groups and Final grades
- [ ] Ensure the Comment Instructions container is displayed
    -  [ ] Ensure the text box displays the message:
    - > Please enter your reasons for the choices you made.
    - [ ] Click on the text box to modify the comment instructions. Ensure they are modifiable and persistent throughout reloading the form.
- [ ] Ensure the Availability container is displayed
    - [ ] Ensure the Open and Close dates are empty
    - [ ] Click on the `open` date:
        - [ ] Ensure the time is automatically set to 9:00AM
        - [ ] Click on a date
        - [ ] Ensure the correct date/time displays in the date box
    - [ ] Click on the `close` date:
        - [ ] Ensure the time is automatically set to 11:59AM
        - [ ] Click on a date
        - [ ] Ensure the correct date/time displays in the date box
- [ ] Click `Save` and ensure a success message appears:
    >Assessments and availability updated successfully.
    - [ ] Check that a calendar event has been created for the start and end of the flex choice window in Canvas.

### Assessment Edge Cases
- [ ] Create 3 new Assessments with no fields filled in.

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 |  |  |  |
| Assignment 2 |  |  |  |
| Final        |  |  |  |
>Reset Course

- [ ] Create 2 new Assessments. One with the title "Title >"
>Invalid special character in title

- [ ] Create 1 new Assessment with 100 for all numerical fields.
>You must enter at least two assessments.

- [ ] Create 3 new assessments with 2 non-flexible:

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 50 | 50 | 50 |
| Assignment 2 | 25 | 25 | 25 |
| Final        | 25 | 10 | 100 |
>You must make at least two assessments flexible.

- [ ] Create 3 new assessments with a negative value in each column:

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | -0.5 | 10 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Highlight negative value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | -5 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Highlight negative value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 10 | -5 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Highlight negative value

- [ ] Create 3 new assessments with a default value not adding to 100

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 9.8 | 5 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Default assessments should add up to 100%.

- [ ] Create 3 new assessments with a default value not adding to 100

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 9.8 | 5 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Default assessments should add up to 100%.


- [ ] Create 3 new assessments with a minimum value > default value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 11 | 80 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Minimum must be lower than or equal to the default

- [ ] Create 3 new assessments with a maximum value < default value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 5 | 9 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Maximum must be higher than or equal to the default

- [ ] Create 3 new assessments with a maximum value < default value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 5 | 9 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Maximum must be higher than or equal to the default

- [ ] Create 3 new assessments with an impossible max value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 10 | 90 |
| Assignment 2 | 10 | 10 | 80 |
| Final        | 80 | 10 | 80 |
>Total % exceeds 100 when choosing this Max %. Please decrease to 80 or decrease the total Min % of other assessments to 10

- [ ] Create 3 new assessments with an impossible min value

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 0 | 80 |
| Assignment 2 | 10 | 10 | 10 |
| Final        | 80 | 10 | 80 |
>Total % cannot reach 100 when choosing this Min %. Please increase to 10.00 or increase the total Max % of other assessments to 100



### Availability
- [ ] Leave both dates blank
>Please enter a date x2
- [ ] Leave one date blank
>Please enter a date
- [ ] Enter a close date/time before the open date/time
>Close date should be after open date
- [ ] Change the calender event to a different date/time
    >Calendar mismatch
    >
    >The date you have selected in Flexible Assessment does not match the date in the calendar on Canvas. You can change the date of the Calendar by selecting "Change Calendar" to match what has been set in Flexible Assessment. Or you can select "Change Flex Dates" to change the end date of the availability to match the calendar date in Canvas.
    - [ ] Click `Change Calendar` and ensure that the Calendar date moves back to the original time
    - [ ] Click `Change Flex Dates` and ensure that the Flex moves to new calendar time

## Student Choices
### Display
- [ ] Ensure the Student Chosen Weights container is displayed
- [ ] Ensure the list contains all of the students in the course
- [ ] Ensure that the percentages add up to 100% for each row
- [ ] Select the `Student` column to test sorting by student names
- [ ] Select the `Chose Percentages` column to test sorting by chosen percentages
- [ ] Select the each assignment column to sort by chosen weight
- [ ] Select the `Comments` column to sort by student comment
- [ ] Search for a student by name. Ensure that student appears
- [ ] Search for a non-existent student by name. Ensure no student appears
- [ ] Select the `Show x entries` and change the view to 25. Ensure the table expands to include 25 students
- [ ] Press the `Next` and `Previous` page buttons to go between pages
- [ ] Select each page number and ensure each page of the table appears

### Export
- [ ] Select `Export` and choose `Percentages` to download a csv of student choices
    - [ ] Ensure the a file titled `Students_<course_name>-<date/time>` downloads
    - [ ] Ensure that the number of rows and the number of entries in the table match
    - [ ] Ensure that the order of the table is sorted by student ID
    - [ ] Ensure that the name data and student ID data are separated
- [ ] Select `Export` and choose `Change log` to download a csv of changes to the course Flexible Assessment app
    - [ ] Ensure the change log contains the most recent changes made by the user

### Student Actions
- [ ] Select a student and ensure the `Actions` dropdown button appears next to Search
- [ ] Select an **enabled** student and ensure that the `Enable` item is not selectable
- [ ] Select a **disabled** student and ensure that the `Disable` item is not selectable
- [ ] Select a **disabled and an enabled** student and ensure that both the `Disable` and `Enable` items are selectable
- [ ] Select an **enabled** student and select `Disable`. Ensure they display (disabled) on the table
- [ ] Select a **disabled** student and select `Enable`. Ensure they no longer display (disabled) on the table
- [ ] Select a student with **chosen** grades (Yes) and select `Reset`. Ensure that `Chosen Percentages` is Yes, and ensure that the default grades appear. Ensure that the **\*** appears demarkating an instructor override.
- [ ] Select a student **without** chosen grades (No) and select `Reset`. Ensure that `Chosen Percentages` is still No, and ensure that the default grades appear.
- [ ] Select students **with and without** chosen grades (No and Yes) and select `Reset`. Ensure that `Chosen Percentages` is still No for the non-chosen students and Yes for the students who chose grades. Ensure that the default grades appear for all students.

### Student Override
- [ ] Select a student name to open the override page
- [ ] Ensure the Assessments container appears with the correct student name and number shown
- [ ] Under `Desired %`, enter a desired percentage totalling to 100% *within the min and max bounds* different from the default. Ensure the total shows 100%.
    - [ ] Press `submit` and ensure it redirects to student choices table.
    - [ ] Ensure the changed student has an asterisk **\*** after the Chose Percentages status indicating instructor override.
    - [ ] Ensure the changed student has the new overriden percentages shown in the table.
- [ ] Select the `Back` button and ensure it redirects to the Student Chosen Weight table *without changing student choices*.
#### Edge Cases
- [ ] Set up the Assessments table using the following data:

| Assessment | Default % | Minimum % | Maximum % |
|-|-:|-:|-:|
| Assignment 1 | 10 | 10 | 80 |
| Assignment 2 | 10 | 10 | 10 |
| Final        | 80 | 10 | 80 |

- [ ] Fill in a student Assessments override table with the following data outside of the minimum:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **9**    |
| Assignment 2 |   **11**   |
| Final        |   **80**   |
> Success and redirect to Student Chosen Weights

- [ ] Fill in a student Assessments override table with the following data outside of the maximum:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **9**    |
| Assignment 2 |   **10**   |
| Final        |   **81**   |
> Success and redirect to Student Chosen Weights

- [ ] Fill in a student Assessments override table with the following data less than 100:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **10**    |
| Assignment 2 |   **9.5**   |
| Final        |   **80**   |
> Error: Total flex has to add up to 100%, currently it is 99.50%

- [ ] Fill in a student Assessments override table with the following data greater than 100:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **10**    |
| Assignment 2 |   **10**   |
| Final        |   **80.5**   |
> Error: Total flex has to add up to 100%, currently it is 100.5%

- [ ] Fill in a student Assessments override table with the a weight greater than 100:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **10**    |
| Assignment 2 |   **10**   |
| Final        |   **101**   |
> Error: Ensure this value is less than or equal to 100.

- [ ] Fill in a student Assessments override table with the a weight greater than 100:

|    Title     |  Desired % |
|      -       |     -:     |
| Assignment 1 |   **10**    |
| Assignment 2 |   **10**   |
| Final        |   **-1**   |
> Error: Ensure this value is greater than or equal to 0.

## Final Grades Matching

### Match Assessments to Canvas Assignment Groups
- [ ] Ensure the "Match Assessments to Canvas Assignment Groups" container is displayed at the top of the Final Grades page.
- [ ] For each assessment, ensure a dropdown or selection box is present to match it to a Canvas Assignment Group.
- [ ] Attempt to match all assessments to unique Canvas Assignment Groups.
    - [ ] Ensure each assessment can only be matched to one group.
    - [ ] Ensure no group can be matched to more than one assessment.
- [ ] Attempt to leave an assessment unmatched and try to proceed.
    > Error: All assessments must be matched to a Canvas Assignment Group before proceeding.
- [ ] Change a match and ensure the selection updates correctly.
- [ ] Save the matches and reload the page.
    - [ ] Ensure the matches persist after reload.
- [ ] Attempt to match an assessment to a group that has no assignments.
    > Warning: Selected group has no assignments. Please choose a group with assignments.
- [ ] Ensure a help tooltip or info icon is present explaining the purpose of matching.
- [ ] Ensure the "Save Matches" button is disabled until all assessments are matched.

## Final Grades Table

### Display
- [ ] Ensure the Final Grades container is displayed
- [ ] Ensure the table lists all students in the course
- [ ] Ensure the following columns are present:
    - Student Name
    - Student ID
    - Chosen Percentages
    - Instructor Override (if applicable)
    - Final Grade (calculated)
    - Status (Submitted/Not Submitted)
    - Comments
- [ ] Ensure the percentages for each assessment are displayed for each student
- [ ] Ensure the final grade is calculated based on the chosen or overridden percentages
- [ ] Ensure that students with instructor override have an asterisk **\*** or other indicator in the table
- [ ] Ensure the table supports sorting by Student Name, Student ID, Final Grade, and Status
- [ ] Search for a student by name or ID and ensure correct filtering
- [ ] Select the `Show x entries` and change the view to 25. Ensure the table expands to include 25 students
- [ ] Press the `Next` and `Previous` page buttons to go between pages
- [ ] Select each page number and ensure each page of the table appears

### Export
- [ ] Select `Export` and choose `Final Grades` to download a CSV of final grades
    - [ ] Ensure a file titled `FinalGrades_<course_name>-<date/time>` downloads
    - [ ] Ensure the number of rows and entries match the table
    - [ ] Ensure the order of the table is sorted by student ID
    - [ ] Ensure that the name, student ID, and final grade data are separated

### Grade Submission
- [ ] Ensure there is a `Submit Grades to Canvas` button
    - [ ] Click the button and confirm submission
    - [ ] Ensure a confirmation dialog appears before submission
    - [ ] Ensure a success message appears after successful submission:
        > Final grades submitted to Canvas successfully.
    - [ ] Ensure the status column updates to "Submitted" for all students
    - [ ] Attempt to submit grades again and ensure a warning or prevention of duplicate submission

### Edge Cases
- [ ] Ensure students with missing chosen percentages display a warning or default to instructor-set values
- [ ] Ensure students with incomplete or invalid data are highlighted and not submitted
- [ ] Attempt to submit grades with one or more students missing required data
    > Error: Cannot submit grades. Please resolve missing or invalid data for highlighted students.
- [ ] Edit a student's final grade manually (if allowed) and ensure the change is reflected and marked as an override
- [ ] Revert a manual override and ensure the grade returns to the calculated value

### Comments and Audit Log
- [ ] Select a student and view their comment history and audit log
    - [ ] Ensure all changes to final grades are logged with timestamp, user, and action
    - [ ] Ensure instructor comments are displayed and can be edited or added

### Permissions
- [ ] Ensure only users with instructor/admin permissions can access the Final Grades page and submit grades
- [ ] Attempt to access the page as a student or unauthorized user
    > Access denied or redirected to home page
