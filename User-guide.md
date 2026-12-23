# Using Shortlist

Run `python app.py` in the project folder. You can use the sample records immediately. The **Guide** button inside the app gives a shorter version of these instructions.

## Browser controls

| Page | What you can do |
| --- | --- |
| Overview | Open one of the four record lists. Select a calendar day to see its interviews. Arrows move a week at a time. **Today** returns to the current date. |
| Candidates | Add a unique ID, name and optional email. Select a row to edit or delete it. |
| Jobs | Add a unique ID, title and optional department. Select a row to rename the job or update its department. |
| Applications | Choose a saved candidate and a job. Select the new row to change its stage or open the interview form. Save any stage change before switching forms. |
| Interviews | Schedule a time. Click an existing interview to change the interviewer, time or mode. Delete the interview to cancel the booking. |
| Reports | Read the current totals, see each job's counts or export the overall stage totals as CSV. Select a stage label to open that filtered list. |

On each list you can search any displayed record value, including a partial name or an ID. Applications have a stage filter. Interviews have a date filter. Click **Clear** to remove the filters. On small phones, swipe the wider tables sideways. Selecting any part of a data row opens the record.

On the overview, each large number counts all saved rows of that type. The small bars show seven daily counts. Candidates, jobs and applications look back six days through today. Interviews show today through the next six days. Dots below calendar dates mark bookings. The main pipeline counts applications in each current stage.

## Numbered menu

Use `python app.py --cli`. Press Enter after each answer. Options 1–3 save the primary records. Option 1 asks only for candidate ID, name and job ID. It reuses an existing job or temporarily uses the new job ID as the title. Rename it with option 10. Option 1 leaves the application creation step to option 4.

| Option | Action |
| --- | --- |
| 4 | Create an application using candidate ID and job ID |
| 5 | Enter an application ID and choose a stage number |
| 6 | Enter an application ID, an interviewer ID, local date and time, then a mode number |
| 7 | Print the number of applications at each stage |
| 8 | Search all four lists. Press Enter with no search term to see every record |
| 9, 10 | Update candidate or job details. An empty optional value clears that field |
| 11 | Change the appointment using the interview ID, for example IV101 |
| 12 | Select a type and ID. Type YES only after checking the displayed record |
| 13 | Choose a new CSV filename. The menu refuses to overwrite an existing file |
| 0 | Exit the menu |

## Input rules

- IDs use 1–20 letters or digits, with optional hyphens or underscores after the first character. Shortlist converts them to uppercase. Reuse the same ID for a particular interviewer.
- Dates and times use the local clock. The menu format is `YYYY-MM-DD HH:MM`, for example `2026-01-05 10:00`. Past dates are allowed so the assignment's example can be reproduced.
- A candidate can apply to different jobs. Each candidate and job combination can have only one application.
- An interviewer or application can appear only once at the same minute. Different interviewers can meet different applicants at the same time. The system records a start time only.
- A new booking moves **Applied** or **Screening** to **Interview**. Other stages stay as selected. Rescheduling or cancelling leaves the current stage unchanged. Edit it manually when needed.
- Deletion checks links. Remove linked interviews first, then the application, then an unused candidate or job. Make a backup before demonstrating deletion.

## Common issues

| Symptom | Fix |
| --- | --- |
| Python command missing | Check `py -3 --version` on Windows or `python3 --version` on Linux. Use an institution-approved Python installation. |
| Browser did not open | Leave the terminal running. Paste the address it prints into a modern browser. |
| Address already in use | Try `python app.py --port 8080`. |
| Application list is empty | Add a candidate and a job, then use **New application**. |
| A meeting is missing from today | Open Interviews, clear the search box and choose the saved date. |
| A record appears only in one interface | Check the database path printed at startup. Use the same path in both, then refresh the browser. |
| A101 is already taken | Use the ID that the app actually assigns, or start with a new practice database. |
| Error saving a file | Extract the ZIP into a writable folder. Check permissions and the log beside the database. |
