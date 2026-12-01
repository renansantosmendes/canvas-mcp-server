# Tools reference

Every tool returns Canvas data, or `{"error": "..."}` when a call fails.

Two tools change Canvas data: `create_module` and `create_quiz`. Every other tool is read-only.

## Courses

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_courses` | read | none | List the published courses with an active enrollment for this token. |
| `get_course` | read | `course_id` | Show the name, code, term, dates and number of students of a course. |

## Your account

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `get_my_account` | read | none | Show the account of the token owner: name, id and login. |
| `get_my_profile` | read | none | Show the profile of the token owner, including the bio and avatar. |
| `list_my_courses` | read | none | List every course the token owner is enrolled in, in any state. |
| `list_my_favorite_courses` | read | none | List the courses the token owner marked as favorites. |
| `list_my_todo_items` | read | none | List the to-do items of the token owner, such as pending submissions. |
| `list_my_upcoming_events` | read | none | List the upcoming events and due dates of the token owner. |
| `list_my_missing_submissions` | read | none | List the assignments the token owner has not submitted yet. |
| `list_my_activity_stream` | read | none | List the recent activity of the token owner across all courses. |
| `list_my_files` | read | none | List the files stored in the personal files area of the token owner. |

## People and groups

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_course_users` | read | `course_id`, `enrollment_type`='student' | List the people enrolled in a course, filtered by role. |
| `list_enrollments` | read | `course_id` | List the enrollments of a course, with role and state of each person. |
| `list_sections` | read | `course_id` | List the sections of a course. |
| `list_groups` | read | `course_id` | List the student groups of a course. |

## Assignments

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_assignments` | read | `course_id` | List the assignments of a course, with due dates and points. |
| `list_assignment_groups` | read | `course_id` | List the assignment groups of a course and their weights. |

## Modules

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_modules` | read | `course_id` | List the modules of a course, in the order students see them. |
| `create_module` | **write** | `course_id`, `name`, `published`=False | Create a module in a course. This changes the course, so confirm first. |

## Quizzes

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `create_quiz` | **write** | `course_id`, `title`, `questions`, `options`=None | Create a quiz with its questions in a course. This changes the course. |

## Content

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_pages` | read | `course_id` | List the wiki pages of a course. |
| `list_course_files` | read | `course_id` | List the files uploaded to a course. |
| `list_discussion_topics` | read | `course_id` | List the discussion topics and announcements of a course. |

## Assessment and grading

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_quizzes` | read | `course_id` | List the quizzes of a course, with their type and publication state. |
| `list_rubrics` | read | `course_id` | List the grading rubrics of a course. |
| `list_outcome_groups` | read | `course_id` | List the learning outcome groups of a course. |
| `get_outcome_results` | read | `course_id` | Show the learning outcome results of a course. |
| `list_custom_gradebook_columns` | read | `course_id` | List the custom columns of the gradebook, such as attendance. |
| `get_late_policy` | read | `course_id` | Show the late submission policy of a course. |

## Course settings

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_course_tabs` | read | `course_id` | List the navigation tabs of a course and whether each is hidden. |
| `get_course_settings` | read | `course_id` | Show the settings of a course, such as visibility and grading options. |
| `list_course_features` | read | `course_id` | List the Canvas features that are enabled or available for a course. |
| `list_external_tools` | read | `course_id` | List the external LTI tools installed in a course. |
| `list_content_migrations` | read | `course_id` | List the content imports and copies made into a course. |
| `list_collaborations` | read | `course_id` | List the collaborative documents of a course. |

## Analytics

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `get_course_activity` | read | `course_id` | Show the daily page views and participation of a course. |
| `get_assignment_analytics` | read | `course_id` | Show the submission statistics of each assignment of a course. |

## Communication and calendar

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_conversations` | read | none | List the message conversations of the token owner. |
| `list_calendar_events` | read | `start_date`='', `end_date`='' | List calendar events between two dates. |
| `list_planner_items` | read | `start_date`='', `end_date`='' | List the planner items, such as assignments and quizzes, in a range. |

## Institution

| Tool | Type | Arguments | Description |
| --- | --- | --- | --- |
| `list_terms` | read | `account_id`=1 | List the academic terms of an account, such as 2026/2. |
| `list_account_outcome_groups` | read | `account_id`=1 | List the learning outcome groups defined at the account level. |
