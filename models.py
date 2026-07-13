from datetime import date as date_cls

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # An Exercise has many WorkoutExercises
    workout_exercises = db.relationship(
        'WorkoutExercise',
        back_populates='exercise',
        cascade='all, delete-orphan'
    )

    # An Exercise has many Workouts through WorkoutExercises
    workouts = db.relationship(
        'Workout',
        secondary='workout_exercises',
        back_populates='exercises',
        viewonly=True
    )

    __table_args__ = (
        # Table constraint #1: name must not be an empty string
        CheckConstraint("length(name) > 0", name='ck_exercise_name_not_empty'),
        # Table constraint #2: an exercise name must be unique
        UniqueConstraint('name', name='uq_exercise_name'),
    )

    ALLOWED_CATEGORIES = ('cardio', 'strength', 'flexibility', 'balance')

    # Model validation #1: category must be one of an allowed set of values
    @validates('category')
    def validate_category(self, key, category):
        if category is None or category.lower() not in self.ALLOWED_CATEGORIES:
            raise ValueError(
                f"category must be one of {self.ALLOWED_CATEGORIES}"
            )
        return category.lower()

    # Model validation #2: name must be present and reasonably sized
    @validates('name')
    def validate_name(self, key, name):
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if len(name) > 100:
            raise ValueError("name must be 100 characters or fewer")
        return name.strip()

    def __repr__(self):
        return f'<Exercise {self.id}: {self.name} ({self.category})>'


class Workout(db.Model):
    __tablename__ = 'workouts'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date_cls.today)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    # A Workout has many WorkoutExercises
    workout_exercises = db.relationship(
        'WorkoutExercise',
        back_populates='workout',
        cascade='all, delete-orphan'
    )

    # A Workout has many Exercises through WorkoutExercises
    exercises = db.relationship(
        'Exercise',
        secondary='workout_exercises',
        back_populates='workouts',
        viewonly=True
    )

    __table_args__ = (
        # Table constraint: duration_minutes must be a positive number
        CheckConstraint('duration_minutes > 0', name='ck_workout_duration_positive'),
    )

    # Model validation: duration_minutes must be a positive integer
    @validates('duration_minutes')
    def validate_duration_minutes(self, key, value):
        if value is None or not isinstance(value, int) or value <= 0:
            raise ValueError("duration_minutes must be a positive integer")
        return value

    def __repr__(self):
        return f'<Workout {self.id} on {self.date}>'


class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    # A WorkoutExercise belongs to a Workout
    workout = db.relationship('Workout', back_populates='workout_exercises')
    # A WorkoutExercise belongs to an Exercise
    exercise = db.relationship('Exercise', back_populates='workout_exercises')

    __table_args__ = (
        # Table constraint: reps must be a non-negative number if provided
        CheckConstraint('reps IS NULL OR reps >= 0', name='ck_we_reps_nonnegative'),
        # Table constraint: sets must be a non-negative number if provided
        CheckConstraint('sets IS NULL OR sets >= 0', name='ck_we_sets_nonnegative'),
    )

    # Model validation: at least one of reps/sets/duration_seconds must be set
    @validates('reps', 'sets', 'duration_seconds')
    def validate_non_negative(self, key, value):
        if value is not None and value < 0:
            raise ValueError(f"{key} must be a non-negative integer")
        return value

    def __repr__(self):
        return (f'<WorkoutExercise {self.id} workout={self.workout_id} '
                f'exercise={self.exercise_id}>')
