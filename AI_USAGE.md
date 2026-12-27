# AI usage documentation

## Tools and models

- Claude (Claude Sonnet 5.6, by Anthropic), used in the claude.ai chat interface

## How AI was used

AI was used as a guide and coding assistant, one step at a time.

| AI did | I did |
|---|---|
| Explained the setup and Git workflow | Installed the tools, ran the commands, managed branches and merges |
| Generated most of the code and tests | Added the files to the project and ran them locally |
| Helped diagnose errors | Reported the tracebacks and applied the fixes |
| Drafted the documentation, including this file | Tested the API in Swagger UI, ran pytest and took the screenshots |

## How the work was checked

- Endpoints tested manually in Swagger UI, including error cases
- 18 pytest tests passed against PostgreSQL
- Secrets kept in `.env`, which is not committed

## Configuration

- Claude memory and personal response preferences (short, direct answers) were enabled
- Files shared with the AI: the assignment brief and grading rubric

## Prompts

1. Before starting this task, tell me what to set up (Git etc.), then we will go step by step. (With the assignment brief and rubric.)
2. Terminal output of each setup, Git and database step, followed by "next".
3. Explain how a request to POST /events/{id}/registrations flows through main.py, schemas.py, services.py and models.py.
4. Why lock the event row during registration? What could go wrong without it?
5. How does my JWT login work, and how is a protected route checked?
6. Review my project against the rubric and tell me its weakest points.
7. Quiz me on db.py and services.py, one question at a time.
8. Screenshots of Swagger responses, for checking.
9. "Where to paste it" (the 409 response description).
10. "How to test" (registration and authentication endpoints).
11. Error tracebacks from `fastapi dev` (indentation errors).
12. "What to test" (registrations).
13. pytest output with no tests collected, then "18 tests passed, what's next?"

