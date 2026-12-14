# PTE API 
Welcome to the PTE API repository. This repository contains all the files needed to run the PTE API, as well as the frontend script designed for basic student interaction.

This API is built using FASTAPI. All database interactions are through SQLAlchemy. Database migration and versioning is through Alembic.

## API Structure

`main.py` is the API's main file. Simply run `main` to start up the API. All endpoints are sorted into routers based on functionality

- `pte_functions` This router contains all endpoints related to the PTE.
- `aggregates` This router contains endpoints for aggregated data on student scores and assignment averages.
- `authentication` This router contains two endpoint used to interact with GitHub's device authentication flow.

## Supporting Files

#### `config.py`
This file is used to safely access environment variables in `.env`. Import the `Settings` object and use dot notation to access the variables.

#### `dockerManager.py'
To run PTE images, the API needs to interact with the Docker Daemon. This file assists with that interaction.

#### `frontend.py` 
Student frontend. Dependent upon `auth.py`.

#### `auth.py` 
This file runs the GitHub device authentication flow and gets a user access token.

#### `models.py` 
SQLAlchemy database table models.

#### `schemas.py` 
HTTP request and response schemas.

## Set up and Use
There are two set up steps for the API.

1. First, the `.env` needs to set up. The `.env` contains the url for the PostgreSQL database, a Docker Credential key used to interact with the Docker Daemon, a GitHub client id for a GitHub app, and a GitHub client secret for a GitHub app. The last two are used in the GitHub device authentication flow.
2. The API needs access to a PostgreSQL server. The URL for this server is given in `.env`. No manual server setup is require. Before starting the server for the fist tim, run `alembic revision --autogenerate -m <message>` followed by `alembic upgrade head`. This automatically creates all the needed tables.

With those steps complete, the API can be used. Here are some notes on use:

- Students should only interact with the API through `fronted.py`. Students should give their email, the name of the assignment they are testing for, and the file they wish to test as command line arguments when running `frontend.py`. Once the test is finished, the score and testing output is printed for the student.
- Students will need a GitHub accounts to use the API. Specifically, they will need to enable to public email. This is the email the API checks to confirm the student's identity.
- `frontend.py` does not need to be run from within this directory. It can be distributed to student for them to use on their own machines. The url `frontend.py` uses will need to be configured.
