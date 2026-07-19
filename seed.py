#!/usr/bin/env python3

from datetime import date

from server.app import app
from server.models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    db.drop_all()
    db.create_all()

    exercises = [
        Exercise(name='Squat', category='Strength', equipment_needed=True),
        Exercise(name='Push-Up', category='Strength', equipment_needed=False),
        Exercise(name='Plank', category='Core', equipment_needed=False),
        Exercise(name='Running', category='Cardio', equipment_needed=False),
    ]

    workouts = [
        Workout(date=date(2026, 7, 1), duration_minutes=40, notes='Lower body strength day'),
        Workout(date=date(2026, 7, 3), duration_minutes=35, notes='Upper body and core focus'),
        Workout(date=date(2026, 7, 5), duration_minutes=25, notes='Quick cardio session'),
    ]

    db.session.add_all(exercises + workouts)
    db.session.commit()

    workout_exercises = [
        WorkoutExercise(workout=workouts[0], exercise=exercises[0], reps=10, sets=4, duration_seconds=0),
        WorkoutExercise(workout=workouts[1], exercise=exercises[1], reps=15, sets=3, duration_seconds=0),
        WorkoutExercise(workout=workouts[1], exercise=exercises[2], reps=0, sets=0, duration_seconds=90),
        WorkoutExercise(workout=workouts[2], exercise=exercises[3], reps=0, sets=0, duration_seconds=1200),
    ]

    db.session.add_all(workout_exercises)
    db.session.commit()

    print('Seed data loaded successfully.')
