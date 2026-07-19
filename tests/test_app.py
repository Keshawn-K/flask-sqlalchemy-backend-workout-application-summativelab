import unittest
from datetime import date

from server.app import app
from server.models import db, Exercise, Workout, WorkoutExercise


class WorkoutAPITestCase(unittest.TestCase):
    def setUp(self):
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['TESTING'] = True

        self.client = app.test_client()

        with app.app_context():
            db.drop_all()
            db.create_all()

            exercise = Exercise(name='Squat', category='Strength', equipment_needed=True)
            workout = Workout(date=date(2026, 7, 1), duration_minutes=30, notes='Test workout')
            db.session.add_all([exercise, workout])
            db.session.commit()

            workout_exercise = WorkoutExercise(
                workout=workout,
                exercise=exercise,
                reps=10,
                sets=3,
                duration_seconds=0,
            )
            db.session.add(workout_exercise)
            db.session.commit()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_home(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'message': 'Workout Tracker API is running'})

    def test_list_workouts(self):
        response = self.client.get('/workouts')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIsInstance(data, list)
        self.assertEqual(data[0]['duration_minutes'], 30)
        self.assertGreater(len(data[0]['workout_exercises']), 0)

    def test_create_exercise_success(self):
        payload = {'name': 'Lunge', 'category': 'Strength', 'equipment_needed': False}
        response = self.client.post('/exercises', json=payload)
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['name'], 'Lunge')
        self.assertEqual(data['category'], 'Strength')

    def test_create_exercise_validation_error(self):
        payload = {'name': '', 'category': 'Strength', 'equipment_needed': False}
        response = self.client.post('/exercises', json=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn('errors', response.get_json())

    def test_add_exercise_to_workout_invalid(self):
        payload = {'reps': 0, 'sets': 0, 'duration_seconds': 0}
        response = self.client.post('/workouts/1/exercises/1/workout_exercises', json=payload)
        self.assertEqual(response.status_code, 400)
        payload_data = response.get_json()
        self.assertIn('_schema', payload_data['errors'])

    def test_delete_workout(self):
        response = self.client.delete('/workouts/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn('deleted successfully', response.get_json()['message'])

    def test_get_exercise_includes_workout(self):
        response = self.client.get('/exercises/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['name'], 'Squat')
        self.assertGreater(len(data['workout_exercises']), 0)


if __name__ == '__main__':
    unittest.main()
