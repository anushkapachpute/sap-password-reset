Yes — the **intended flow is the same**, but I’d tighten the documentation so there is absolutely no ambiguity about the initial scope.

The key correction is: **email and Streamlit are not implementation items in Phase 1.** Notification is only simulated through console/text output. Streamlit and real email are explicitly deferred until the console POC is completely tested.

I’d use the following two files. Replace your current `PROJECT_PLAN.md` with the first one, and create the second as `README.md`.

# SAP Password Reset Agent — Local POC

## 1. Objective

Build a small, fully local Python proof of concept that demonstrates automated SAP password-reset handling.

The POC will simulate the SAP environment and demonstrate the complete workflow:

```text
SAP User Request
      ↓
Console Application
      ↓
Deterministic Workflow
      ↓
MCP Tools
      ↓
SQLite User Database
      ↓
Mock SAP Service
      ↓
Temporary Password
      ↓
Notification Simulation
      ↓
Audit Log
```

The initial POC will require:

* No real SAP system
* No cloud services
* No LLM
* No API key
* No Streamlit
* No SMTP
* No MailHog
* No real email system

Everything will run locally.

---

# 2. Initial POC Scope

## Included

* Python
* SQLite
* FastAPI
* Uvicorn
* MCP Python SDK
* Deterministic workflow
* Console-based interaction
* Mock SAP service
* Simulated SAP admin authentication
* Temporary password generation
* Notification simulation
* Text-file output
* Audit logging
* Unit/component tests
* End-to-end console testing

## Explicitly NOT Included Initially

* Streamlit
* Real email
* SMTP
* MailHog
* Microsoft Graph
* Real SAP connectivity
* Cloud LLM
* OpenAI API
* Any external API key
* Production authentication
* Production secret manager
* Docker/Kubernetes

These may be added only after the console-based POC is completely working and tested.

---

# 3. Core Architecture

```text
                    ┌─────────────────────┐
                    │      SAP User       │
                    └──────────┬──────────┘
                               │
                               │ Password Reset Request
                               ▼
                    ┌─────────────────────┐
                    │   Console App       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Deterministic       │
                    │ Workflow            │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     MCP Server      │
                    └──────────┬──────────┘
                               │
             ┌─────────────────┼──────────────────┐
             │                 │                  │
             ▼                 ▼                  ▼
      ┌─────────────┐  ┌─────────────┐   ┌─────────────┐
      │   SQLite    │  │  Mock SAP   │   │ Notification│
      │   Database  │  │   Service   │   │ Simulation  │
      └─────────────┘  └─────────────┘   └─────────────┘
                               │                  │
                               │                  ▼
                               │           Console / Text
                               │                  File
                               ▼
                        Temporary Password

                               │
                               ▼
                        ┌─────────────┐
                        │ Audit Log   │
                        └─────────────┘
```

---

# 4. Important Security Boundary

The normal SAP user must never directly perform the privileged password-reset operation.

The simulated roles are:

```text
USER
ADMIN
```

The USER can:

```text
Submit password-reset request
```

The USER cannot:

```text
Execute password reset
```

The privileged password-reset operation is performed by the MCP tool using simulated admin credentials.

The admin credentials will:

* Never be stored in SQLite
* Never be hard-coded in Python
* Never be returned to the user
* Never be written to audit logs

For the POC they will be supplied through environment variables.

Example:

```text
SAP_ADMIN_USERNAME
SAP_ADMIN_PASSWORD
```

These will contain fake POC credentials only.

---

# 5. Database

SQLite will initially contain simulated SAP user information.

## users

Fields:

```text
id
employee_id
username
email
full_name
status
role
```

Example records:

```text
U1001 | john.smith | john@example.com | John Smith | ACTIVE | USER
U1002 | jane.doe   | jane@example.com  | Jane Doe   | ACTIVE | USER
U1003 | disabled   | disabled@example.com | Disabled User | INACTIVE | USER
```

---

# 6. Mock SAP Service

A small FastAPI application will simulate the SAP backend.

Initial endpoints:

```text
GET  /users/{employee_id}
POST /users/{employee_id}/reset-password
```

The password-reset endpoint will:

1. Authenticate the simulated SAP admin.
2. Check whether the user exists.
3. Check whether the user is active.
4. Generate a temporary password.
5. Store the temporary password in the mock SAP data.
6. Return the temporary password.
7. Never expose the admin credentials.

Architecture:

```text
MCP reset_sap_password
          │
          │ admin credentials
          ▼
     Mock SAP API
          │
          ▼
      SAP User
```

---

# 7. MCP Tools

The MCP server will expose controlled operations.

## Tool 1 — check_user

Input:

```text
employee_id
```

Purpose:

Determine whether the user exists.

---

## Tool 2 — validate_user

Input:

```text
employee_id
```

Purpose:

Determine whether the user is eligible for password reset.

Checks:

* User exists
* User is active
* User is not disabled
* Required information exists

---

## Tool 3 — reset_sap_password

Input:

```text
employee_id
```

Purpose:

Perform the privileged password reset through the Mock SAP service.

This is the most sensitive MCP operation.

---

## Tool 4 — send_notification

Input:

```text
employee_id
email
temporary_password
```

Purpose:

**Simulate** an email notification.

It will initially:

1. Print the notification to the console.
2. Write the notification to:

```text
data/notifications.txt
```

There will be:

* No SMTP
* No MailHog
* No external email provider

---

## Tool 5 — write_audit_log

Input:

```text
employee_id
action
status
details
```

Purpose:

Record workflow activity.

Temporary passwords must never be written to the audit log.

---

# 8. Deterministic Workflow

There is no LLM in the initial POC.

The workflow is deterministic:

```text
START
  │
  ▼
Receive request from console
  │
  ▼
Extract employee ID
  │
  ▼
check_user
  │
  ├── User not found ──→ FAIL
  │
  ▼
validate_user
  │
  ├── User inactive ──→ FAIL
  │
  ▼
reset_sap_password
  │
  ├── Reset failed ──→ FAIL
  │
  ▼
Generate temporary password
  │
  ▼
send_notification
  │
  ├── Notification failed ──→ Record failure
  │
  ▼
write_audit_log
  │
  ▼
SUCCESS
```

---

# 9. Console Interface

All interaction will initially happen through the terminal.

Example:

```text
====================================
 SAP PASSWORD RESET POC
====================================

Enter employee ID:
> U1001

Enter request:
> I forgot my SAP password

Processing...

[1] Request received
[2] Checking user...
[3] User found
[4] Validating user...
[5] User eligible
[6] Resetting SAP password...
[7] Password reset successful
[8] Generating notification...
[9] Notification written
[10] Audit log written

Password reset completed successfully.
```

No web UI is required.

---

# 10. Notification Simulation

The initial POC does NOT send a real email.

Instead, it generates:

```text
----------------------------------------
PASSWORD RESET NOTIFICATION
----------------------------------------

To: john@example.com
Employee ID: U1001

Your SAP password has been reset.

Temporary Password:
Temp@12345

Please log in and change your password.

----------------------------------------
```

The notification will be:

```text
Console output
+
data/notifications.txt
```

Once the entire POC works, this component can later be replaced by a real email implementation.

---

# 11. Audit Logging

Every significant action should be recorded.

Examples:

```text
REQUEST_RECEIVED
USER_CHECK
USER_VALIDATION
PASSWORD_RESET_STARTED
PASSWORD_RESET_SUCCESS
PASSWORD_RESET_FAILED
NOTIFICATION_GENERATED
NOTIFICATION_FAILED
WORKFLOW_COMPLETED
WORKFLOW_FAILED
```

Audit records should contain:

```text
timestamp
employee_id
action
status
details
```

Never log:

```text
Admin password
Temporary password
Other secrets
```

---

# 12. Project Structure

Final target structure:

```text
sap-password-reset-poc/
│
├── PROJECT_PLAN.md
├── README.md
├── requirements.txt
├── .env
├── .gitignore
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── schema.sql
│   │   └── seed.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py
│   │
│   ├── sap/
│   │   ├── __init__.py
│   │   └── mock_sap.py
│   │
│   ├── mcp/
│   │   ├── __init__.py
│   │   └── server.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── password_service.py
│   │   ├── notification_service.py
│   │   └── audit_service.py
│   │
│   └── agent/
│       ├── __init__.py
│       └── workflow.py
│
├── data/
│   ├── sap_poc.db
│   └── notifications.txt
│
└── tests/
    ├── test_database.py
    ├── test_mock_sap.py
    ├── test_mcp.py
    ├── test_notification.py
    └── test_workflow.py
```

We will create this incrementally, not all at once.

---

# 13. Development Phases

## Phase 1 — Environment

* [ ] Verify Python
* [ ] Create virtual environment
* [ ] Create project directory
* [ ] Create requirements.txt
* [ ] Create .gitignore
* [ ] Create initial package structure

### Test

Verify Python environment and imports.

---

## Phase 2 — SQLite

* [ ] Create database
* [ ] Create users table
* [ ] Seed sample users
* [ ] Implement database connection
* [ ] Implement user lookup
* [ ] Implement status validation

### Tests

* [ ] Existing user
* [ ] Unknown user
* [ ] Active user
* [ ] Inactive user

---

## Phase 3 — Mock SAP

* [ ] Create FastAPI application
* [ ] Create mock SAP data
* [ ] Create user lookup endpoint
* [ ] Create password-reset endpoint
* [ ] Implement simulated admin authentication
* [ ] Generate temporary passwords

### Tests

* [ ] Existing SAP user
* [ ] Unknown SAP user
* [ ] Valid admin credentials
* [ ] Invalid admin credentials
* [ ] Successful password reset
* [ ] Failed password reset

---

## Phase 4 — MCP

* [ ] Install MCP SDK
* [ ] Create MCP server
* [ ] Implement `check_user`
* [ ] Implement `validate_user`
* [ ] Implement `reset_sap_password`
* [ ] Implement `send_notification`
* [ ] Implement `write_audit_log`

### Tests

Test every MCP tool independently.

---

## Phase 5 — Notification Simulation

* [ ] Create notification service
* [ ] Format notification
* [ ] Print notification to console
* [ ] Write notification to text file

### Tests

* [ ] Correct recipient
* [ ] Correct employee ID
* [ ] Temporary password included in notification
* [ ] File created correctly

No real email infrastructure.

---

## Phase 6 — Audit

* [ ] Create audit service
* [ ] Log successful operations
* [ ] Log failed operations
* [ ] Ensure passwords are never logged

### Tests

* [ ] Success entry
* [ ] Failure entry
* [ ] Sensitive data exclusion

---

## Phase 7 — Deterministic Workflow

* [ ] Receive console request
* [ ] Parse employee ID
* [ ] Call `check_user`
* [ ] Call `validate_user`
* [ ] Call `reset_sap_password`
* [ ] Call `send_notification`
* [ ] Call `write_audit_log`
* [ ] Handle failures
* [ ] Return final result

---

# 14. Test Scenarios

## Happy Path

```text
U1001
```

Expected:

```text
User found
User validated
Password reset
Notification generated
Audit created
SUCCESS
```

---

## Unknown User

```text
U9999
```

Expected:

```text
USER_NOT_FOUND
```

No password reset.

---

## Inactive User

Expected:

```text
USER_NOT_ELIGIBLE
```

No password reset.

---

## Invalid Admin Credentials

Expected:

```text
ADMIN_AUTHENTICATION_FAILED
```

No password reset.

---

## Mock SAP Unavailable

Expected:

```text
SAP_SERVICE_UNAVAILABLE
```

Workflow fails safely.

---

## Notification Failure

Expected:

```text
PASSWORD_RESET_SUCCESS
NOTIFICATION_FAILED
```

The audit trail must make the distinction clear.

---

# 15. Testing Philosophy

We will never build the entire system first and test it at the end.

For every component:

```text
BUILD
  ↓
TEST
  ↓
FIX
  ↓
CONFIRM
  ↓
NEXT COMPONENT
```

This is mandatory for this POC.

---

# 16. Final End-to-End Test

The final console test should demonstrate:

```text
User
 ↓
Console
 ↓
Deterministic Workflow
 ↓
MCP
 ↓
SQLite User Validation
 ↓
Mock SAP
 ↓
Temporary Password
 ↓
Notification Simulation
 ↓
Text File
 ↓
Audit Log
 ↓
SUCCESS
```

The final POC should work entirely on the local machine.

---

# 17. Deferred Phase — AFTER POC Completion

Only after the console-based POC passes all tests will we consider:

### Phase 8 — Web UI

Add:

```text
Streamlit
```

The existing workflow and MCP tools should remain unchanged.

---

### Phase 9 — Real Email

Replace:

```text
Console/Text File Notification
```

with:

```text
Real Email Provider / SMTP / Microsoft Graph
```

The notification interface should remain unchanged.

---

### Phase 10 — LLM

Replace:

```text
Deterministic Request Parsing
```

with:

```text
LLM-based Intent Detection
```

The MCP tools should remain unchanged.

---

### Phase 11 — Real SAP

Replace:

```text
Mock SAP Service
```

with:

```text
Real SAP Integration
```

The workflow should continue using the same logical MCP operation:

```text
reset_sap_password
```

---

# 18. Master Checklist

* [ ] Python environment
* [ ] Project structure
* [ ] SQLite database
* [ ] Sample SAP users
* [ ] Database tests
* [ ] Mock SAP service
* [ ] Mock SAP authentication
* [ ] Mock SAP reset operation
* [ ] Mock SAP tests
* [ ] MCP server
* [ ] MCP tools
* [ ] MCP tests
* [ ] Notification simulation
* [ ] Console notification
* [ ] Text-file notification
* [ ] Audit logging
* [ ] Audit tests
* [ ] Deterministic workflow
* [ ] Happy-path test
* [ ] Unknown-user test
* [ ] Inactive-user test
* [ ] Invalid-admin test
* [ ] SAP-service-failure test
* [ ] Notification-failure test
* [ ] Security/sensitive-data test
* [ ] Complete end-to-end console test
* [ ] Documentation
* [ ] POC completion

### Deferred until AFTER completion

* [ ] Streamlit
* [ ] Real email
* [ ] LLM
* [ ] Real SAP
* [ ] Production authentication
* [ ] Production secrets management
* [ ] Production deployment

---

# 19. Current Status

**Planning: COMPLETE**

**Current phase: Phase 1 — Environment Setup**

**Next action: Create the Python project and virtual environment.**

We will proceed one building block at a time and test each block before moving forward.

# SAP Password Reset Agent — Local POC

A small Python proof of concept for automating an SAP password-reset workflow using a deterministic workflow, MCP tools, SQLite, and a simulated SAP backend.

## Current Scope

This project is intentionally designed to be **minimal and completely local**.

### We ARE using

* Python
* SQLite
* FastAPI
* Uvicorn
* MCP
* Deterministic workflow
* Console-based interaction
* Mock SAP service
* Simulated SAP admin credentials
* Temporary password generation
* Notification simulation
* Text-file output
* Audit logging

### We are NOT using initially

* Streamlit
* Real email
* SMTP
* MailHog
* Microsoft Graph
* Real SAP
* LLM
* OpenAI API
* Any external API key
* Cloud services

The goal is to first make the entire workflow work reliably from the **console**.

Only after the console POC is completely tested will we add additional capabilities.

---

## Problem Statement

Normally, an SAP user who forgets their password creates a request that is handled by an IT/helpdesk team.

The process may involve:

1. User submits request.
2. IT receives request.
3. IT identifies the user.
4. An administrator performs the password reset.
5. A temporary password is generated.
6. The user is notified.
7. The user logs in and changes the temporary password.

The objective of this POC is to demonstrate how this process could be automated using an agent-style workflow and MCP tools.

---

## POC Architecture

```text
                    SAP User
                       |
                       | Password Reset Request
                       v
                +---------------+
                |    Console    |
                +-------+-------+
                        |
                        v
                +---------------+
                | Deterministic |
                |   Workflow    |
                +-------+-------+
                        |
                        v
                +---------------+
                |  MCP Server   |
                +-------+-------+
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      +-------+     +-------+    +-----------+
      |SQLite |     | Mock  |    |Notification|
      |       |     | SAP   |    | Simulation |
      +-------+     +-------+    +-----------+
                        |              |
                        |              +--> Console
                        |              |
                        |              +--> Text file
                        |
                        v
                Temporary Password

                        |
                        v
                  Audit Logging
```

---

## Why No LLM?

The initial version deliberately does not use an LLM.

The workflow is deterministic:

```text
Request
   ↓
Identify Employee
   ↓
Check User
   ↓
Validate User
   ↓
Reset Password
   ↓
Generate Notification
   ↓
Audit
```

This makes the POC easier to understand, test, debug, and demonstrate.

An LLM can be added later for natural-language intent detection without changing the MCP tool architecture.

---

## Why No Streamlit?

The first version is intentionally console-only.

We want to prove that the backend workflow works before introducing a UI.

After the complete workflow is tested, Streamlit can be added as a thin front end.

---

## Why No Real Email?

The first version does not send emails.

Instead, the notification service will:

```text
Print notification to console
+
Write notification to data/notifications.txt
```

This lets us test the complete notification flow without introducing SMTP, MailHog, Microsoft Graph, or any other email dependency.

Real email can be added later.

---

## Why Mock SAP?

We don't want the first POC to depend on access to an actual SAP environment.

A small FastAPI application will simulate SAP.

It will provide operations such as:

```text
GET /users/{employee_id}
POST /users/{employee_id}/reset-password
```

The mock service will simulate:

* SAP users
* User status
* Admin authentication
* Password reset
* Temporary password generation

Later, the mock service can be replaced by a real SAP integration.

---

## User and Admin Separation

The POC simulates two types of users:

### SAP User

Can:

```text
Submit password-reset request
```

Cannot:

```text
Perform password reset
```

### SAP Admin

Can perform the privileged password-reset operation.

The simulated admin credentials are kept outside SQLite and source code using environment variables.

Example:

```text
SAP_ADMIN_USERNAME
SAP_ADMIN_PASSWORD
```

These are fake credentials for the POC.

---

## MCP Tools

The initial MCP server will expose:

```text
check_user
validate_user
reset_sap_password
send_notification
write_audit_log
```

The workflow interacts with these controlled tools rather than directly manipulating the underlying components.

---

## Notification Simulation

Example console output:

```text
----------------------------------------
PASSWORD RESET NOTIFICATION
----------------------------------------

To: john@example.com
Employee ID: U1001

Your SAP password has been reset.

Temporary Password:
Temp@12345

Please log in and change your password.

----------------------------------------
```

The same notification will be written to:

```text
data/notifications.txt
```

No actual email will be sent.

---

## Project Structure

```text
sap-password-reset-poc/
│
├── PROJECT_PLAN.md
├── README.md
├── requirements.txt
├── .env
├── .gitignore
│
├── app/
│   ├── database/
│   ├── models/
│   ├── sap/
│   ├── mcp/
│   ├── services/
│   └── agent/
│
├── data/
│   ├── sap_poc.db
│   └── notifications.txt
│
└── tests/
```

The folders will be created incrementally as we build the POC.

---

## Development Approach

We will build one component at a time.

For every component:

```text
1. Build
2. Run
3. Test
4. Fix
5. Confirm
6. Move to next component
```

We will not wait until the end to discover integration problems.

---

## Build Sequence

### Phase 1

Python environment and project structure.

### Phase 2

SQLite database and sample users.

### Phase 3

Mock SAP FastAPI service.

### Phase 4

MCP server and tools.

### Phase 5

Notification simulation.

### Phase 6

Audit logging.

### Phase 7

Deterministic end-to-end workflow.

### Phase 8 — After POC

Streamlit.

### Phase 9 — After POC

Real email.

### Phase 10 — After POC

Optional LLM.

### Phase 11 — After POC

Real SAP integration.

---

## Final Goal

The first completed POC should allow us to run something similar to:

```text
$ python -m app.main

====================================
 SAP PASSWORD RESET POC
====================================

Enter employee ID:
> U1001

Enter request:
> I forgot my SAP password

Processing...

[1] Request received
[2] User found
[3] User validated
[4] Password reset requested
[5] Password reset successful
[6] Notification generated
[7] Audit log written

Password reset completed successfully.
```

At the end of the initial POC:

```text
Python
   +
SQLite
   +
Mock SAP
   +
MCP
   +
Deterministic Workflow
   +
Console
   +
Notification Simulation
   +
Audit Log
```

will work together locally.

---

## Important

**Do not add Streamlit, real email, MailHog, an LLM, or real SAP integration while implementing the initial POC.**

Those are explicitly deferred until the complete console-based workflow has been built and tested.

See `PROJECT_PLAN.md` for the detailed implementation checklist.



uvicorn app.sap.mock_sap:app --host 127.0.0.1 --port 8000
python -m app.console

uvicorn app.web:app --host 127.0.0.1 --port 8001 --reload

U1001
U1003
U2378