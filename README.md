# Recruitment Portal Application API

## Deliverable

This is a local, simulated REST API for recruitment applications. It provides health,
list/filter, detail, create, update, and delete operations.

## Run

Requires Python 3.9 or newer. No third-party packages are required.

```text
cd task2_application_api
python app.py
```

The API listens at `http://127.0.0.1:8000`.

## Endpoints

- `GET /health`
- `GET /applications?status=pending&role=owner&reviewer_role=recruiter&offset=0&limit=10`
- `GET /applications/APPLICATION-0001`
- `POST /applications`
- `PATCH /applications/APPLICATION-0001`
- `DELETE /applications/APPLICATION-0001`

Example create/update payload:

```json
{
  "application_id": "APPLICATION-0099",
  "role": "owner",
  "status": "pending",
  "submitted_date": "Submitted Date 99",
  "reviewer_role": "recruiter"
}
```

## Assumptions and decisions

- The available local resources appear to be Task 1 resources, while the request is for
  Task 2. The Task 2 resource links could not be reached from this environment, so the
  implementation uses the local supplied recruitment mock/practice files only.
- `mock-input.json` is synthetic seed data. `applications.json` is created from it on
  first run and subsequent changes persist locally.
- The API keeps the supplied field names and values. Only documented practice values
  are accepted for `role`, `status`, and `reviewer_role`.
- `APPLICATION-\d{4}` is an API constraint derived from the supplied identifiers.
- `submitted_date` is preserved as text because the supplied mock data contains
  placeholders (`Submitted Date 1`, not ISO dates), despite the local dictionary
  describing ISO date/time. The API does not silently alter or invent dates.
- PATCH may update fields except `application_id`; POST requires all fields.
- DELETE is a simulated hard delete.
- Authentication and authorization are out of scope for this local exercise.

## Validation

Run:

```text
python -m unittest -v test_app.py
```

The focused suite covers:

1. Normal list/filter and detail retrieval.
2. Missing required input.
3. A constraint violation.

Validation results should be captured in `validation.csv` or saved test output.

## Limitations

- This is an in-memory/local-file API, not a production database service.
- No network authentication, TLS, rate limiting, or deployment configuration is included.
- Task 2 PDFs, Task 2 dataset guide, and downloadable Task 2 inputs were not reachable
  in this environment, so exact Task 2 acceptance details could not be verified.
- The supplied practice values are placeholders and must not be treated as real records.
