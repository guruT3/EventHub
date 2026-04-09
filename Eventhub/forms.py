from flask_wtf import FlaskForm
from wtforms import HiddenField, IntegerField, SelectField, StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[
        DataRequired(message='Name is required'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters')
    ])
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Invalid email address')
    ])
    
    phone = StringField('Phone', validators=[
        Length(min=10, max=15, message='Phone number must be 10-15 digits')
    ])
    
    subject = StringField('Subject', validators=[
        DataRequired(message='Subject is required'),
        Length(min=5, max=200, message='Subject must be between 5 and 200 characters')
    ])
    
    message = TextAreaField('Message', validators=[
        DataRequired(message='Message is required'),
        Length(min=10, max=1000, message='Message must be between 10 and 1000 characters')
    ])
    
    submit = SubmitField('Send Message')


class EventRegistrationForm(FlaskForm):
    event_id = HiddenField('Event ID', validators=[DataRequired()])
    
    # Personal Information
    name = StringField('Full Name', validators=[
        DataRequired(message='Name is required')
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Invalid email address')
    ])
    
    roll_no = StringField('Roll Number', validators=[
        DataRequired(message='Roll number is required')
    ])
    
    phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required'),
        Length(min=10, max=15, message='Phone number must be 10-15 digits')
    ])
    
    department = SelectField('Department', 
        choices=[
            ('', 'Select Department'),
            ('CSE', 'Computer Science Engineering'),
            ('ECE', 'Electronics & Communication'),
            ('ME', 'Mechanical Engineering'),
            ('CE', 'Civil Engineering'),
            ('EE', 'Electrical Engineering'),
            ('IT', 'Information Technology'),
            ('Other', 'Other')
        ],
        validators=[DataRequired(message='Department is required')]
    )
    
    year = SelectField('Year', 
        choices=[
            ('', 'Select Year'),
            ('1', '1st Year'),
            ('2', '2nd Year'),
            ('3', '3rd Year'),
            ('4', '4th Year')
        ],
        validators=[DataRequired(message='Year is required')]
    )
    
    # Team Information (Optional for team events)
    team_name = StringField('Team Name (If Team Event)', 
        validators=[Optional(), Length(max=100)]
    )
    
    team_size = IntegerField('Team Size', 
        validators=[Optional(), NumberRange(min=1, max=10, message='Team size must be between 1-10')]
    )
    
    # Additional Information
    special_requirements = TextAreaField('Special Requirements / Additional Information', 
        validators=[Optional(), Length(max=500, message='Maximum 500 characters')]
    )
    
    submit = SubmitField('Register for Event')