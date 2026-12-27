# API test screenshots

## Create an account

`POST /auth/register` → **201**

![Create an account](screenshots/01-register-user.png)

## Log in

`POST /auth/token` → **200**

![Log in](screenshots/02-login.png)

## Create an event

`POST /events` → **201**

![Create an event](screenshots/03-create-event.png)

## List events

`GET /events` → **200**

![List events](screenshots/04-list-events.png)

## Get one event

`GET /events/{id}` → **200**

![Get one event](screenshots/05-get-event.png)

## Update an event

`PUT /events/{id}` → **200**

![Update an event](screenshots/06-update-event.png)

## Register an attendee

`POST /events/{id}/registrations` → **201**

![Register an attendee](screenshots/07-register.png)

## Duplicate registration

`POST /events/{id}/registrations` → **409**

![Duplicate registration](screenshots/08-duplicate.png)

## List registrations

`GET /events/{id}/registrations` → **200**

![List registrations](screenshots/10-list-registrations.png)

## Cancel a registration

`DELETE /registrations/{id}` → **204**

![Cancel a registration](screenshots/11-cancel.png)

## Search and pagination

`GET /events?title=&skip=&limit=` → **200**

![Search and pagination](screenshots/12-search.png)

## Invalid input

`POST /events` → **422**

![Invalid input](screenshots/13-validation.png)

## Delete an event

`DELETE /events/{id}` → **204**

![Delete an event](screenshots/14-delete-event.png)

## No token

`POST /events` → **401**

![No token](screenshots/15-unauthorized.png)

## Unit tests

`pytest -v` → **18 passed**

![Unit tests](screenshots/16-tests.png)

