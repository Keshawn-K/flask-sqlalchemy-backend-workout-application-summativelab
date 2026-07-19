from marshmallow import Schema, ValidationError, fields, validates_schema, validate

class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1))
    category = fields.Str(required=True, validate=validate.Length(min=1))
    equipment_needed = fields.Boolean(required=True)
    workout_exercises = fields.Nested('WorkoutExerciseSchema', many=True, dump_only=True, exclude=('exercise',))

class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1))
    notes = fields.Str(allow_none=True)
    workout_exercises = fields.Nested('WorkoutExerciseSchema', many=True, dump_only=True, exclude=('workout',))

class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    reps = fields.Int(required=True, validate=validate.Range(min=0))
    sets = fields.Int(required=True, validate=validate.Range(min=0))
    duration_seconds = fields.Int(required=True, validate=validate.Range(min=0))
    exercise = fields.Nested(ExerciseSchema, dump_only=True, only=('id', 'name', 'category', 'equipment_needed'))
    workout = fields.Nested(WorkoutSchema, dump_only=True, only=('id', 'date'))

    @validates_schema
    def validate_volume(self, data, **kwargs):
        reps = data.get('reps', 0)
        sets = data.get('sets', 0)
        duration_seconds = data.get('duration_seconds', 0)
        if not ((reps > 0 and sets > 0) or duration_seconds > 0):
            raise ValidationError(
                'WorkoutExercise must include either a positive duration_seconds or a positive reps and sets pair.'
            )
