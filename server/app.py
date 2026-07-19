from datetime import date

from flask import Flask, jsonify, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError

from server.models import db, Exercise, Workout, WorkoutExercise
from server.schemas import (
    ExerciseSchema,
    WorkoutExerciseSchema,
    WorkoutSchema,
)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.sort_keys = False

migrate = Migrate(app, db)
db.init_app(app)

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_exercise_schema = WorkoutExerciseSchema()
workout_exercises_schema = WorkoutExerciseSchema(many=True)

@app.errorhandler(ValidationError)
def handle_validation_error(error):
    return make_response(jsonify({'errors': error.normalized_messages()}), 400)

@app.errorhandler(404)
def handle_not_found(error):
    return make_response(jsonify({'error': 'Resource not found'}), 404)

@app.route('/')
def home():
    return jsonify({'message': 'Workout Tracker API is running'})

@app.route('/workouts', methods=['GET'])
def list_workouts():
    workouts = Workout.query.order_by(Workout.date.desc()).all()
    return jsonify(workouts_schema.dump(workouts))

@app.route('/workouts/<int:workout_id>', methods=['GET'])
def get_workout(workout_id):
    workout = Workout.query.get_or_404(workout_id)
    return jsonify(workout_schema.dump(workout))

@app.route('/workouts', methods=['POST'])
def create_workout():
    payload = request.get_json() or {}
    data = workout_schema.load(payload)
    workout = Workout(**data)
    db.session.add(workout)
    db.session.commit()
    return jsonify(workout_schema.dump(workout)), 201

@app.route('/workouts/<int:workout_id>', methods=['DELETE'])
def delete_workout(workout_id):
    workout = Workout.query.get_or_404(workout_id)
    db.session.delete(workout)
    db.session.commit()
    return jsonify({'message': f'Workout {workout_id} deleted successfully'})

@app.route('/exercises', methods=['GET'])
def list_exercises():
    exercises = Exercise.query.order_by(Exercise.name).all()
    return jsonify(exercises_schema.dump(exercises))

@app.route('/exercises/<int:exercise_id>', methods=['GET'])
def get_exercise(exercise_id):
    exercise = Exercise.query.get_or_404(exercise_id)
    return jsonify(exercise_schema.dump(exercise))

@app.route('/exercises', methods=['POST'])
def create_exercise():
    payload = request.get_json() or {}
    data = exercise_schema.load(payload)
    exercise = Exercise(**data)
    db.session.add(exercise)
    db.session.commit()
    return jsonify(exercise_schema.dump(exercise)), 201

@app.route('/exercises/<int:exercise_id>', methods=['DELETE'])
def delete_exercise(exercise_id):
    exercise = Exercise.query.get_or_404(exercise_id)
    db.session.delete(exercise)
    db.session.commit()
    return jsonify({'message': f'Exercise {exercise_id} deleted successfully'})

@app.route('/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises', methods=['POST'])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = Workout.query.get_or_404(workout_id)
    exercise = Exercise.query.get_or_404(exercise_id)
    payload = request.get_json() or {}
    data = workout_exercise_schema.load(payload)

    workout_exercise = WorkoutExercise(
        workout=workout,
        exercise=exercise,
        reps=data['reps'],
        sets=data['sets'],
        duration_seconds=data['duration_seconds'],
    )
    db.session.add(workout_exercise)
    db.session.commit()
    return jsonify(workout_exercise_schema.dump(workout_exercise)), 201

if __name__ == '__main__':
    app.run(port=5555, debug=True)
