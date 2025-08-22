from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random

'''
Install the required packages first: 
Open the Terminal in PyCharm (bottom left). 

On Windows type:
python -m pip install -r requirements.txt

On MacOS type:
pip3 install -r requirements.txt

This will install the packages from requirements.txt for this project.
'''

app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)

    def to_dict(self):
        dictionary = {}

        for column in self.__table__.columns:
            # Create a new dictionary entry;
            # where the key is the name of the column
            # and the value is the value of the column
            dictionary[column.name] = getattr(self, column.name)
        return dictionary


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


# HTTP GET - Read Record
@app.route("/random")
def random_cafe():
    """Get a random cafe."""
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()
    random_cafe = random.choice(all_cafes)

    return jsonify(cafe = random_cafe.to_dict())

@app.route("/all")
def all_cafes():
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()
    return jsonify(cafes=
                   [cafe.to_dict() for cafe in all_cafes]
                   )
@app.route("/search")
def get_cafe_at_location():
    query_location = request.args.get('loc')
    result = db.session.execute(db.select(Cafe).where(Cafe.location == query_location))
    located_cafes = result.scalars().all()
    if located_cafes:
                return jsonify(cafes=
                               [cafe.to_dict() for cafe in located_cafes])
    else:
        return jsonify(error={"Not Found": "Sorry, we don't have a cafe at that location."}), 404

# HTTP POST - Create Record
@app.route("/add", methods=["POST"] )
def add_new_cafe():
    """Add a new cafe to the database. """
    new_cafe = Cafe(
       name = request.form.get("name"),
       map_url =request.form.get("map_url"),
       img_url =  request.form.get("img_url"),
       location = request.form.get("loc"),
       has_sockets=bool(request.form.get("sockets")),
       has_toilet=bool(request.form.get("toilet")),
       has_wifi=bool(request.form.get("wifi")),
       can_take_calls=bool(request.form.get("calls")),
       seats=request.form.get("seats"),
       coffee_price=request.form.get("coffee_price"),
    )
    db.session.add(new_cafe)
    db.session.commit()
    return jsonify(response={"success": "Successfully added the new cafe."})


# HTTP PUT/PATCH - Update Record
@app.route("/update-price/<int:cafe_id>", methods=["PATCH"] )
def update_cafe(cafe_id):
    """Update an existing cafe in the database."""
    new_price = request.form.get("price")
    cafe_to_update = db.session.execute(db.select(Cafe).where(Cafe.id == cafe_id)).scalar()
    if not cafe_to_update:
        return jsonify(error={"Not Found": "Sorry, a cafe with that id was not found in the database."}), 404
    print(cafe_id)
    print(cafe_to_update)
    # Update CAFE PRICE
    cafe_to_update.coffee_price = new_price
    print(cafe_to_update.coffee_price)
    db.session.commit()
    return jsonify(response={"success": "Successfully updated the price.",
                             "new_coffee_price": cafe_to_update.coffee_price,
                              "caffe_name" : cafe_to_update.name

                             }), 200



# HTTP DELETE - Delete Record
@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"] )
def delete_cafe(cafe_id):
    """Update an existing cafe in the database."""
    api_key = request.args.get("api_key")
    if api_key != "TopSecretAPIKey":
        return jsonify(error={"Sorry, it is not allowed. Make sure you have the correct api-key"}), 403
    # Check if cafe exists
    cafe_to_delete = db.session.execute(db.select(Cafe).where(Cafe.id == cafe_id)).scalar()
    print(cafe_to_delete)
    if not cafe_to_delete:
        return jsonify(error={"Not Found": "Sorry, a cafe with that id was not found in the database."}), 404
    # Delete CAFE
    db.session.delete(cafe_to_delete)
    db.session.commit()
    return jsonify(response={"success": "Successfully deleted"}), 200

if __name__ == '__main__':
    app.run(debug=True)
