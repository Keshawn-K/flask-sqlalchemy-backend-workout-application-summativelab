# Workout Tracker API

A Flask backend API for tracking workouts and reusable exercises. It uses Flask, SQLAlchemy, Flask-Migrate, and Marshmallow for validation and serialization.

## Installation

1. Install dependencies:
   ```bash
   pipenv install
   ```

2. Initialize the database and apply migrations:
   ```bash
   pipenv run flask --app server.app db init
   pipenv run flask --app server.app db migrate -m "Initial migration"
   pipenv run flask --app server.app db upgrade
   ```

3. Seed the database:
   ```bash
   pipenv run python seed.py
   ```

## Run

Start the API:
```bash
pipenv run flask --app server.app run --port=5555
```

## Tests

Run the unit tests:
```bash
pipenv run python -m unittest discover tests
```

## Endpoints

- `GET /workouts` - List all workouts
- `GET /workouts/<id>` - Get one workout with associated exercises and volume details
- `POST /workouts` - Create a new workout
- `DELETE /workouts/<id>` - Delete a workout and its associated workout exercises
- `GET /exercises` - List all exercises
- `GET /exercises/<id>` - Get an exercise with associated workouts
- `POST /exercises` - Create an exercise
- `DELETE /exercises/<id>` - Delete an exercise and its associated workout exercises
- `POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` - Add an exercise to a workout with reps/sets/duration

## Notes

- The app validates data at the database, model, and schema levels.
- `WorkoutExercise` requires either a positive duration or a positive reps/sets pair.
