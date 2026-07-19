from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates, relationship

db = SQLAlchemy()

class Exercise(db.Model):
    __tablename__ = 'exercises'
    __table_args__ = (
        UniqueConstraint('name', name='uq_exercise_name'),
        CheckConstraint("name != ''", name='check_exercise_name_not_empty'),
        CheckConstraint("category != ''", name='check_exercise_category_not_empty'),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    workout_exercises = relationship(
        'WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan'
    )
    workouts = relationship(
        'Workout', secondary='workout_exercises', back_populates='exercises', viewonly=True
    )

    @validates('name', 'category')
    def validate_non_empty_string(self, key, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f'{key} must be a non-empty string')
        return value.strip()

    @validates('equipment_needed')
    def validate_equipment(self, key, value):
        if not isinstance(value, bool):
            raise ValueError('equipment_needed must be a boolean')
        return value

class Workout(db.Model):
    __tablename__ = 'workouts'
    __table_args__ = (
        CheckConstraint('duration_minutes > 0', name='check_workout_duration_positive'),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    workout_exercises = relationship(
        'WorkoutExercise', back_populates='workout', cascade='all, delete-orphan'
    )
    exercises = relationship(
        'Exercise', secondary='workout_exercises', back_populates='workouts', viewonly=True
    )

    @validates('duration_minutes')
    def validate_duration_minutes(self, key, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError('duration_minutes must be a positive integer')
        return value

    @validates('notes')
    def validate_notes(self, key, value):
        if value is not None and not isinstance(value, str):
            raise ValueError('notes must be text')
        return value

class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'
    __table_args__ = (
        CheckConstraint('reps >= 0', name='check_reps_non_negative'),
        CheckConstraint('sets >= 0', name='check_sets_non_negative'),
        CheckConstraint('duration_seconds >= 0', name='check_duration_seconds_non_negative'),
        CheckConstraint(
            '(reps > 0 AND sets > 0) OR duration_seconds > 0',
            name='check_workout_exercise_has_volume'
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer, nullable=False, default=0)
    sets = db.Column(db.Integer, nullable=False, default=0)
    duration_seconds = db.Column(db.Integer, nullable=False, default=0)

    workout = relationship('Workout', back_populates='workout_exercises')
    exercise = relationship('Exercise', back_populates='workout_exercises')

    @validates('reps', 'sets', 'duration_seconds')
    def validate_metrics(self, key, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError(f'{key} must be a non-negative integer')
        return value

    @validates('workout_id', 'exercise_id')
    def validate_foreign_keys(self, key, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f'{key} must be a positive integer')
        return value
