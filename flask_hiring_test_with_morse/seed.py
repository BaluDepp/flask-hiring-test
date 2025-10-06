# Seed script to create sample products, locations and movements (~20)
from models import db, Product, Location, ProductMovement
from app import app
from datetime import datetime, timedelta
import random

with app.app_context():
    db.drop_all()
    db.create_all()

    # Create products
    products = [
        Product(product_id='P-A', name='Product A'),
        Product(product_id='P-B', name='Product B'),
        Product(product_id='P-C', name='Product C'),
        Product(product_id='P-D', name='Product D'),
    ]
    db.session.add_all(products)

    # Create locations
    locations = [
        Location(location_id='L-X', name='Location X'),
        Location(location_id='L-Y', name='Location Y'),
        Location(location_id='L-Z', name='Location Z'),
        Location(location_id='L-W', name='Location W'),
    ]
    db.session.add_all(locations)
    db.session.commit()

    # Generate ~20 movements
    movement_templates = []
    now = datetime.utcnow()
    for i in range(1,21):
        pid = random.choice(products).product_id
        # Randomly decide move in, move out, or transfer
        typ = random.choice(['in','out','transfer'])
        if typ == 'in':
            from_loc = None
            to_loc = random.choice(locations).location_id
            qty = random.randint(1,20)
        elif typ == 'out':
            from_loc = random.choice(locations).location_id
            to_loc = None
            qty = random.randint(1,10)
        else:
            l1, l2 = random.sample(locations,2)
            from_loc = l1.location_id
            to_loc = l2.location_id
            qty = random.randint(1,15)
        mv = ProductMovement(
            movement_id=f'MV-{i:03d}',
            timestamp=now - timedelta(days=(20-i)),
            from_location=from_loc,
            to_location=to_loc,
            product_id=pid,
            qty=qty
        )
        movement_templates.append(mv)

    db.session.add_all(movement_templates)
    db.session.commit()
    print('Seed completed.')
