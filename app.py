from flask import Flask,render_template,request,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.utils import secure_filename


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
db = SQLAlchemy(app)

class MyMenu(db.Model):
    id = db.Column(db.Integer,primary_key = True)
    Name = db.Column(db.String(200),nullable=False)
    Image = db.Column(db.String(200),nullable = False)
    Price = db.Column(db.Float,nullable = False)
    Available = db.Column(db.Boolean,nullable = False)
    Created = db.Column(db.DateTime,default = datetime.utcnow)

@app.route('/')
def home():
    items = MyMenu.query.all()
    return render_template('index.html',items = items)

@app.route('/add' , methods = ["GET","POST"])
def add():
    if request.method == "POST":
        name = request.form.get('dish_name')
        price = request.form.get('dish_price')
        available = request.form.get('dish_available')
        file = request.files.get('image')
        filename = secure_filename(file.filename)
        if not name or not price or not available or not file or filename == "":
            return render_template('add.html')
        try:
            price = float(price)
        except:
            return render_template('add.html')
        available = True if available == "Yes" else False 
        file.save('static/uploads/'+filename)
        item = MyMenu(
            Name = name,
            Price = float(price),
            Image = 'uploads/'+filename,
            Available = available
        )
        db.session.add(item)
        db.session.commit()
        return redirect('/')
    else:
        return render_template('add.html')

@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    item = MyMenu.query.get_or_404(id)

    if request.method == "POST":
        # Get form data
        name = request.form.get('dish_name')
        price = request.form.get('dish_price')
        available = request.form.get('dish_available')
        file = request.files.get('image')

        # Validation
        if not name or not price or not available:
            return render_template('update.html', item=item)

        # Convert price
        try:
            price = float(price)
        except ValueError:
            return render_template('update.html', item=item)

        # Convert availability
        available = True if available == "Yes" else False

        # Update fields
        item.Name = name
        item.Price = price
        item.Available = available

        # Handle image (only if new one uploaded)
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save('static/uploads/' + filename)
            item.Image = 'uploads/' + filename

        # Save changes
        db.session.commit()

        return redirect('/')

    return render_template('update.html', item=item)

@app.route("/delete/<int:id>")
def delete(id:int):
    delete_item = MyMenu.query.get_or_404(id)
    try:
        db.session.delete(delete_item)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"error : {e}"
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)