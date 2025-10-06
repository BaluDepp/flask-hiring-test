from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, DateTimeField, SubmitField
from wtforms.validators import DataRequired, Optional

from models import Product, Location

class ProductForm(FlaskForm):
    product_id = StringField('Product ID', validators=[DataRequired()])
    name = StringField('Name', validators=[DataRequired()])
    submit = SubmitField('Save')

class LocationForm(FlaskForm):
    location_id = StringField('Location ID', validators=[DataRequired()])
    name = StringField('Name', validators=[DataRequired()])
    submit = SubmitField('Save')

class MovementForm(FlaskForm):
    movement_id = StringField('Movement ID', validators=[DataRequired()])
    timestamp = DateTimeField('Timestamp (optional)', format='%Y-%m-%d %H:%M:%S', validators=[Optional()])
    from_location = SelectField('From Location', choices=[], validators=[Optional()])
    to_location = SelectField('To Location', choices=[], validators=[Optional()])
    product_id = SelectField('Product', choices=[], validators=[DataRequired()])
    qty = IntegerField('Quantity', validators=[DataRequired()])
    submit = SubmitField('Save')

    def populate_choices(self):
        self.product_id.choices = [(p.product_id, f"{p.product_id} - {p.name}") for p in Product.query.all()]
        locs = [( '', '---')]+[(l.location_id, f"{l.location_id} - {l.name}") for l in Location.query.all()]
        self.from_location.choices = locs
        self.to_location.choices = locs
