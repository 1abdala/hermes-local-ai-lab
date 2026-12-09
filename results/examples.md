# Answers side by side

All inputs are fictional. Scores come from `benchmark/scoring.py`.

## S1 · Summarise announcement

<details><summary>Input</summary>

```text
Subject: Library opening hours during the final examination period

Dear students,
The Main Library (Block C) will extend its opening hours during the final examination period from 5 January 2027 to 23 January 2027. The library will open from 8:00 AM to 2:00 AM on weekdays and 9:00 AM to 10:00 PM on weekends. The 24-hour study room on Level 2 will be closed for maintenance from 5 to 9 January. Students must show their student card at the entrance after 10:00 PM.
- Northbridge University Library
```
</details>

**local** (qwen2.5:1.5b) · score 0.88 · 9.2 s

```text
- Library hours extended to 24 hours from 5 January to 23 January 2027.
- Study room on Level 2 closed for maintenance from 5 to 9 January.
- Show student card after 10:0 PM to enter the library.
```

**cloud** (claude-opus-5-5) · score 1.00 · 4.0 s

```text
- Main Library (Block C) has extended hours from 5 to 23 January 2027: 8:00 AM–2:00 AM on weekdays and 9:00 AM–10:00 PM on weekends.
- The Level 2 24-hour study room will be closed for maintenance from 5 to 9 January.
- After 10:00 PM, show your student card at the entrance.
```

## S2 · Summarise announcement

<details><summary>Input</summary>

```text
Subject: Applications open - Northbridge Merit Scholarship 2027

The Student Affairs Office invites final-year students with a CGPA of at least 3.50 to apply for the Northbridge Merit Scholarship 2027. The scholarship covers full tuition for two semesters and a monthly allowance of RM 800. Submit the online form, your latest transcript and one recommendation letter through the student portal by 20 December 2026, 5:00 PM. Shortlisted candidates will be interviewed on 6 January 2027. Late or incomplete applications will not be considered.
```
</details>

**local** (qwen2.5:1.5b) · score 0.80 · 9.0 s

```text
- Applications open for the Northbridge Merit Scholarship 2027, with a deadline of 20 December 2026, 5:00 PM.
- Eligible students must have a CGPA of at least 3.50 and submit online forms, transcripts, and recommendation letters.
- Scholarship covers full tuition for two semesters and a monthly allowance of RM 800.
- Shortlisted candidates will be interviewed on 6 January 2027.
- Late or incomplete applications will not be considered.
```

**cloud** (claude-opus-5-5) · score 1.00 · 6.5 s

```text
- **Northbridge Merit Scholarship 2027:** for final-year students with CGPA ≥ 3.50. Covers full tuition for two semesters plus RM 800 monthly allowance.
- **Action:** Submit the online form, latest transcript and one recommendation letter via the student portal by **20 December 2026, 5:00 PM**.
- **Interviews:** shortlisted candidates on **6 January 2027**. Late or incomplete applications won't be considered.
```

## S3 · Summarise announcement

<details><summary>Input</summary>

```text
Subject: BITS 3423 Machine Learning - lecture cancelled

Dear class,
The lecture on Tuesday 15 December 2026 (2:00-4:00 PM, Room DK3) is cancelled because Dr. Farah Lim is attending a conference. A replacement lecture will be held on Saturday 19 December 2026 from 9:00 to 11:00 AM in Room DK5. Attendance will be taken. Lab 4 is still due on 17 December as planned.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 13.8 s

```text
- Lecture on Tuesday, 15 December 2026, has been cancelled due to Dr. Farah Lim's conference.
- A replacement lecture will be held on Saturday, 19 December 2026, from 9:00 to 11:00 AM in Room DK5.
- Attendance will be taken for the cancelled lecture.
- Lab 4 is still due on 17 December 2026 as previously scheduled.
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.4 s

```text
- **Cancelled:** BITS 3423 lecture on Tue 15 Dec 2026, 2:00–4:00 PM, Room DK3 (Dr. Farah Lim at a conference).
- **Replacement:** Sat 19 Dec 2026, 9:00–11:00 AM, Room DK5. Attendance will be taken.
- **Still due:** Lab 4 on 17 Dec as planned.
```

## S4 · Summarise announcement

<details><summary>Input</summary>

```text
Subject: Final examination slip and venue change

All students taking BITM 2313 Database Systems: the final examination venue has changed from Hall A to the Sports Complex (Court 2). The date and time remain the same: 12 January 2027, 9:00 AM-12:00 PM. Download your examination slip from the student portal before 8 January 2027; students without a slip will not be allowed to sit the exam. Bring your student card and a non-programmable calculator.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 10.4 s

```text
- Venue change: BITM 2313 Database Systems final examination now at the Sports Complex (Court 2) on 12 January 2027, 9:00 AM-12:00 PM.
- Slip download: Students must download their examination slip from the student portal by 8 January 2027; no slip, no exam.
- Required items: Bring student card and non-programmable calculator.
```

**cloud** (claude-opus-5-5) · score 1.00 · 4.2 s

```text
- **BITM 2313 Database Systems** final exam moved from Hall A to **Sports Complex (Court 2)**. Date and time unchanged: **12 January 2027, 9:00 AM–12:00 PM**.
- **Download your exam slip** from the student portal **before 8 January 2027**. Students without a slip can't sit the exam.
- **Bring** your student card and a non-programmable calculator.
```

## S5 · Summarise announcement

<details><summary>Input</summary>

```text
Subject: Compulsory industrial training briefing for final-year students

The Faculty of Computing will hold a compulsory briefing on industrial training (internship) for all final-year students on Wednesday 16 December 2026 at 10:00 AM in the Main Auditorium. Topics: placement rules, the logbook, and the insurance form. Students who have already secured a placement must upload their offer letter to the training portal by 31 December 2026. Students who cannot attend must email the training coordinator before the briefing with a valid reason.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 10.4 s

```text
- **Date and Time:** Wednesday, 16 December 2026, 10:00 AM, Main Auditorium.
- **Topics:** Placement rules, logbook, and insurance form.
- **Preparation:** Final-year students must upload their placement offer letter to the training portal by 31 December 2026. Students unable to attend must email the training coordinator with a valid reason.
```

**cloud** (claude-opus-5-5) · score 1.00 · 4.0 s

```text
- **Compulsory** industrial training briefing for final-year Faculty of Computing students: **Wednesday 16 Dec 2026, 10:00 AM, Main Auditorium**. Covers placement rules, logbook and insurance form.
- Already have a placement? Upload your offer letter to the training portal by **31 Dec 2026**.
- Can't attend? Email the training coordinator with a valid reason **before the briefing**.
```

## E1 · Extract deadlines

<details><summary>Input</summary>

```text
Date: Mon, 7 Dec 2026
From: Dr. Nadia Rahman
Subject: Software Engineering project milestones

Hi all, here are the remaining milestones for the group project:
- Design document: 14 December 2026, 11:59 PM (submit on the portal)
- Prototype demo: 4 January 2027 during your lab slot
- Final report and source code: 18 January 2027, 5:00 PM
Peer evaluation forms are due together with the final report.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 18.1 s

```text
```json
{
  "deadlines": [
    {
      "item": "Design document",
      "date": "2026-12-14",
      "time": "11:59 PM"
    },
    {
      "item": "Prototype demo",
      "date": "2027-01-04",
      "time": "null"
    },
    {
      "item": "Final report and source code",
      "date": "2027-01-18",
      "time": "5:00 PM"
    }
  ]
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.4 s

```text
{"deadlines": [{"item": "Design document (submit on the portal)", "date": "2026-12-14", "time": "23:59"}, {"item": "Prototype demo (during lab slot)", "date": "2027-01-04", "time": null}, {"item": "Final report and source code", "date": "2027-01-18", "time": "17:00"}, {"item": "Peer evaluation forms", "date": "2027-01-18", "time": "17:00"}]}
```

## E2 · Extract deadlines

<details><summary>Input</summary>

```text
Date: Wed, 9 Dec 2026
From: Teaching Assistant, Data Mining
Subject: Quiz and assignment reminder

Hello class, Quiz 3 is online and closes this Friday at 10:00 PM. Assignment 2 is due exactly two weeks from today at noon. Please do not email your submissions.
```
</details>

**local** (qwen2.5:1.5b) · score 0.00 · 9.2 s

```text
```json
{
  "deadlines": [
    {
      "item": "Quiz 3",
      "date": "2026-12-15",
      "time": "10:00 PM"
    },
    {
      "item": "Assignment 2",
      "date": "2026-12-22",
      "time": "12:00 PM"
    }
  ]
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.4 s

```text
{"deadlines": [{"item": "Quiz 3 closes", "date": "2026-12-11", "time": "22:00"}, {"item": "Assignment 2 due", "date": "2026-12-23", "time": "12:00"}]}
```

## E3 · Extract deadlines

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: Faculty Office
Subject: UPDATED: Final year project poster deadline extended

Dear students, due to the network outage, the deadline for the FYP poster submission has been extended from 15 December 2026 to 22 December 2026 (5:00 PM). The deadline for the FYP logbook (30 December 2026, 11:59 PM) is unchanged.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 10.4 s

```text
```json
{
  "deadlines": [
    {
      "item": "FYP poster submission",
      "date": "2026-12-22",
      "time": "17:00"
    },
    {
      "item": "FYP logbook",
      "date": "2026-12-30",
      "time": "23:59"
    }
  ]
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.3 s

```text
{"deadlines": [{"item": "FYP poster submission", "date": "2026-12-22", "time": "17:00"}, {"item": "FYP logbook", "date": "2026-12-30", "time": "23:59"}]}
```

## E4 · Extract deadlines

<details><summary>Input</summary>

```text
Date: Fri, 11 Dec 2026
From: Student Council
Subject: Thank you for joining Charity Run 2026

Thank you to everyone who joined last Sunday's charity run! We raised RM 12,400 for the children's ward. Photos are now on our page. See you next year!
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 3.4 s

```text
```json
{
  "deadlines": []
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.0 s

```text
{"deadlines": []}
```

## E5 · Extract deadlines

<details><summary>Input</summary>

```text
Date: Mon, 14 Dec 2026
From: Internship Office
Subject: Internship documents

Dear final-year students, please complete the following: (1) the placement confirmation form by 21/12/2026; (2) the insurance declaration by 8 Jan 2027 at 4 pm; (3) the medical check-up is optional. The internship itself starts on 15 March 2027.
```
</details>

**local** (qwen2.5:1.5b) · score 0.80 · 12.3 s

```text
```json
{
  "deadlines": [
    {
      "item": "placement confirmation form",
      "date": "2026-12-21",
      "time": "null"
    },
    {
      "item": "insurance declaration",
      "date": "2027-01-08",
      "time": "16:00"
    },
    {
      "item": "medical check-up",
      "date": "2027-03-15",
      "time": "null"
    }
  ]
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.6 s

```text
{"deadlines": [{"item": "Placement confirmation form", "date": "2026-12-21", "time": null}, {"item": "Insurance declaration", "date": "2027-01-08", "time": "16:00"}]}
```

## R1 · Draft reply

<details><summary>Input</summary>

```text
From: Dr. Farah Lim
Subject: Replacement lecture this Saturday

Dear Alex, please confirm whether you can attend the replacement lecture on Saturday 19 December, 9:00-11:00 AM in DK5.
```
Intent: Confirm you will attend, and ask whether the lecture will be recorded.
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 10.3 s

```text
Subject: Confirmation of Attendance and Recording Request

Dear Dr. Farah Lim,

Thank you for the reminder about the replacement lecture on Saturday, December 19th, 9:00-11:00 AM in DK5.

I am happy to confirm that I will attend the lecture. I would also like to request that the lecture be recorded for future reference. Thank you for your understanding and assistance.

Best regards,  
Alex Tan
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.9 s

```text
Dear Dr. Lim,

Thank you for letting me know. I confirm that I will attend the replacement lecture on Saturday, 19 December, from 9:00 to 11:00 AM in DK5.

May I also ask whether the lecture will be recorded?

Thank you, and I look forward to the session.

Best regards,
Alex Tan
```

## R2 · Draft reply

<details><summary>Input</summary>

```text
From: Mei Wong, Talent Team, Kestrel Analytics
Subject: Interview invitation - Data Intern

Hi Alex, thank you for applying. We would like to invite you to a 45-minute interview. Available slots: Tuesday 15 December at 10:00 AM or Thursday 17 December at 2:00 PM. Please let us know which slot suits you.
```
Intent: Accept the Thursday 2:00 PM slot and ask whether the interview is online or in person.
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 9.2 s

```text
Subject: Re: Interview Invitation - Data Intern

Hi Mei,

Thank you for the invitation. I am excited to join Kestrel Analytics as a Data Intern. I am available for the interview on Thursday, 17 December, at 2:00 PM. Could you please confirm if the interview will be conducted online or in person?

Looking forward to your confirmation.

Best regards,  
Alex Tan
```

**cloud** (claude-opus-5-5) · score 1.00 · 4.0 s

```text
Dear Mei,

Thank you for the invitation to interview for the Data Intern position at Kestrel Analytics.

I would like to confirm the Thursday 17 December slot at 2:00 PM.

Could you please let me know whether the interview will be held online or in person? If it is in person, I would appreciate the address. If it is online, I would appreciate the meeting details.

I look forward to speaking with you.

Best regards,
Alex Tan
```

## R3 · Draft reply

<details><summary>Input</summary>

```text
From: Jason (group mate)
Subject: Report section

Hey Alex, can you send me your part of the report (the evaluation section) by tomorrow so I can merge everything?
```
Intent: Apologise and say you can only send it by Sunday 8 PM because you have an exam tomorrow.
</details>

**local** (qwen2.5:1.5b) · score 0.85 · 6.0 s

```text
Subject: Report Section

Hey Jason,

I'm sorry for the delay. I've been preparing for my exam, and I'll send you my part of the report by Sunday 8 PM. I hope that's okay. Let me know if you need any adjustments or clarifications.

Thanks!
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.3 s

```text
Hi Jason,

Sorry for the inconvenience, but I won't be able to send my part of the report by tomorrow because I have an exam then. I'll send you the evaluation section by Sunday, 8 PM. Apologies for the delay, and thanks for your understanding.

Best regards,
Alex Tan
```

## R4 · Draft reply

<details><summary>Input</summary>

```text
From: Northbridge University Library
Subject: Overdue item - fine RM 6.00

Dear Alex, our records show that the book "Pattern Recognition" is 6 days overdue. A fine of RM 6.00 has been added to your account.
```
Intent: Say you returned the book on 2 December using the drop box and politely ask them to check again and remove the fine.
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 6.9 s

```text
Subject: Re: Overdue Item - Fine RM 6.00

Dear Library,

Thank you for the reminder. I returned the book "Pattern Recognition" on 2 December using the drop box. I hope you can check again and remove the fine.

Best regards,  
Alex Tan
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.1 s

```text
Dear Northbridge University Library team,

Thank you for your email. I returned "Pattern Recognition" on 2 December using the library drop box, so I believe the book may not have been checked in yet.

Could you please check your records again and remove the RM 6.00 fine from my account if the return is confirmed?

Thank you for your help.

Best regards,
Alex Tan
```

## R5 · Draft reply

<details><summary>Input</summary>

```text
From: Industrial Training Coordinator
Subject: Placement status

Dear Alex, please let me know whether you have secured an internship placement for March 2027.
```
Intent: Say you have not confirmed a placement yet, you are waiting for replies from two companies, and you will update the coordinator by 31 December.
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 6.5 s

```text
Subject: Placement Status Update

Hi Alex,

Thank you for your email. I am still awaiting responses from the two companies I have applied to for the internship placement in March 2027. I will update the Industrial Training Coordinator by 31 December with any new developments.

Best regards,  
Alex Tan
```

**cloud** (claude-opus-5-5) · score 1.00 · 3.1 s

```text
Dear Industrial Training Coordinator,

Thank you for checking in. I have not yet confirmed an internship placement for March 2027. I am currently waiting to hear back from two companies regarding my applications.

I will update you on my placement status by 31 December.

Thank you for your patience and support.

Best regards,
Alex Tan
```

## C1 · Classify urgency

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: International Office
Subject: ACTION REQUIRED: student pass renewal

Your student pass expires on 12 December 2026. Submit the renewal documents to the International Office by tomorrow, 11 December, 5:00 PM. Late submission will result in a fine.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 7.7 s

```text
```json
{
  "urgency": "high",
  "reason": "Your student pass will expire soon, and you need to submit the renewal documents by tomorrow."
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.4 s

```text
{"urgency": "high", "reason": "Renewal documents are due tomorrow, 11 December at 5:00 PM, and late submission incurs a fine."}
```

## C2 · Classify urgency

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: Photography Club
Subject: Our December newsletter

Hi members! Here are the best photos from our November photo walk, plus a short guide to night photography. No meeting this month. Happy holidays!
```
</details>

**local** (qwen2.5:1.5b) · score 0.00 · 4.2 s

```text
```json
{
  "urgency": "high",
  "reason": "The club has not met in December, and the newsletter is missing important information about the upcoming event."
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.3 s

```text
{"urgency": "low", "reason": "Informational club newsletter with photos and a guide; no meeting this month and no action required."}
```

## C3 · Classify urgency

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: Academic Affairs
Subject: Course registration for Semester 2

Course registration for Semester 2 opens on 4 January 2027 and closes on 15 January 2027. Students who do not register will be charged a late registration fee.
```
</details>

**local** (qwen2.5:1.5b) · score 0.00 · 4.6 s

```text
```json
{
  "urgency": "high",
  "reason": "Students need to register for Semester 2 courses as soon as possible to avoid late registration fees."
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.3 s

```text
{"urgency": "medium", "reason": "Registration is required but opens 4 January 2027, well over 48 hours from the email date."}
```

## C4 · Classify urgency

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: Hostel Management
Subject: Payment failed - hostel fee

Your hostel fee payment of RM 450 failed. Please pay through the portal by 11:59 PM today, otherwise your room booking for next semester will be released.
```
</details>

**local** (qwen2.5:1.5b) · score 1.00 · 4.2 s

```text
```json
{"urgency": "high", "reason": "Your room booking for next semester will be released if payment is not made by the deadline."}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.3 s

```text
{"urgency": "high", "reason": "The failed RM 450 hostel fee must be paid by 11:59 PM on the email date or the next-semester room booking will be released."}
```

## C5 · Classify urgency

<details><summary>Input</summary>

```text
Date: Thu, 10 Dec 2026
From: Quality Unit
Subject: Teaching evaluation survey

Please complete the teaching evaluation survey for all your courses by 20 December 2026. Students who do not complete it cannot view their final examination results.
```
</details>

**local** (qwen2.5:1.5b) · score 0.00 · 3.8 s

```text
```json
{
  "urgency": "high",
  "reason": "Students' access to final examination results is restricted without completing the survey."
}
```
```

**cloud** (claude-opus-5-5) · score 1.00 · 2.6 s

```text
{"urgency": "medium", "reason": "The survey must be completed by 20 December, which is 10 days away, or final exam results will be withheld."}
```
