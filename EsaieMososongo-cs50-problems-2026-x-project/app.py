import os
import math
import sqlite3
from functools import wraps
from datetime import datetime,timedelta
from flask import Flask, flash, redirect,render_template,request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

# Configure application
app = Flask(__name__)

app.secret_key = "Error"
# connect sql database with our app
def get_db():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row  # lets you access columns by name
    return conn

# use filesystme sessions
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)
def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function



@app.route("/signup",methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # check if any fields have been left blank
        if not username:
            flash("Username cannot be blank")
            return redirect("/signup")
        if not password:
            flash("Password cannot be blank")
            return redirect("/signup")
        if not confirmation: # check if confirmation is left blank
            flash("Confirmation cannot be blank")
            return redirect("/signup")
        if password != confirmation:    # check if password equal confirmation
            flash("Password do not match")
            return redirect("/signup")

        # hash the password
        hash_password = generate_password_hash(password)

        # add the user to the database and check if username already exist
        try:
            db = get_db()
            db.execute("INSERT INTO USERS (username, hash_password) VALUES (?,?)", (username,hash_password))

            db.commit()


        # unique constraint failed, meaning username already existsç
        except sqlite3.IntegrityError:
            flash("Username already taken")
            return redirect("/signup")

        finally:
               db.close()
               
        return redirect("/login")

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear() # wipe any old session first
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

    # did the user type a username? if error and render template
        if not username:
            flash("Username cannot be blank")
            return render_template("login.html")
   # did the user type a password? if error
        if not password:
            flash("Must provide a password")
            return render_template("login.html")
    # get username from database does it match?
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        db.close()

    # if the password or username doesn't match the user
        if user is None or not check_password_hash(user["hash_password"], password):
            flash("Invalid username or password")
            return render_template("login.html")
    #else all good allow the user to login and stamp their session
        session.clear()   # only clear right before setting the new session
        session["user_id"] = user["id"]
        return redirect("/dashboard")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear() # clears session and logs them out
    return redirect("/login")


@app.route("/add_book", methods =["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":
        title = request.form.get("title")

        try:
            total_pages = int(request.form.get("total_pages"))
            current_pages = int(request.form.get("current_pages"))
            pages_per_day = int(request.form.get("pages_per_day"))
        except (ValueError,TypeError):
            flash("Invalid input")
            return redirect("/add_book")

        # pace category
        if pages_per_day <= 0:
            flash("Pages per day must be a positive number")
            return redirect("/add_book")
        if pages_per_day >=  120:
            pace = "aggressive"
        elif pages_per_day >= 25:
            pace = "medium"
        else:
            pace = "slow"

        #calculate the finish date
        pages_left = total_pages - current_pages
        days_needed = math.ceil(pages_left/ pages_per_day)
        finish_date = (datetime.today() + timedelta(days=days_needed)).strftime('%Y-%m-%d %H:%M:%S')

        #add and save everything  to SQL Database

        db = get_db()

        user_id = session["user_id"]

        db.execute("INSERT INTO books (title, total_pages, current_pages, user_id, finish_date, pace, pages_per_day) VALUES (?,?,?,?,?,?,?)",
           (title, total_pages, current_pages, user_id, finish_date, pace, pages_per_day))

        db.commit()
        db.close()

        return redirect("/dashboard")

    return render_template("add_book.html")


@app.route("/")
def index():
    return redirect("/dashboard")


@app.route("/dashboard")
@login_required
def dashboard():
      user_id = session["user_id"]
      db = get_db()

      cursor = db.execute("SELECT id, title, total_pages, current_pages, finish_date, pace FROM books WHERE user_id = ?", (user_id,))
      book_list = []
      books = cursor.fetchall()

      for row in books:
          current_pages = row["current_pages"]
          total_pages = row["total_pages"]
          title = row["title"]
          finish_date = row["finish_date"]
          pace = row["pace"]
          id = row["id"]
          book_list.append({
              "title": title,
              "current_pages": current_pages,
              "total_pages": total_pages,
              "pace": pace,
              "finish_date": finish_date,
              "id": id,
              "progress": round((current_pages / total_pages) * 100)
          })
      db.close()

      return render_template("dashboard.html", books=book_list)

@app.route("/book/<int:id>/update", methods = ["GET", "POST"])
@login_required
def update_book(id):
    if request.method == "POST":

        user_id = session["user_id"]
        try:
            current_pages = int(request.form.get("current_pages"))

        except (ValueError,TypeError):
            flash("invalid input")
            return redirect(f"/book/{id}/update")

        db = get_db()
        cursor = db.execute("SELECT total_pages, pages_per_day FROM books WHERE id = ? and user_id = ?", (id,user_id))


        books = cursor.fetchone()
        total_pages = int(books["total_pages"])
        pages_per_day = int(books["pages_per_day"])

        pages_left = total_pages - current_pages
        days_needed = math.ceil(pages_left/ pages_per_day)
        finish_date = (datetime.today() + timedelta(days=days_needed)).strftime('%Y-%m-%d %H:%M:%S')


        db.execute("UPDATE books SET current_pages = ?, finish_date = ? WHERE id = ? AND user_id = ?", (current_pages, finish_date,id,user_id))

        db.commit()
        db.close()

        return redirect("/dashboard")

    return render_template("update_progress.html", book_id=id)

@app.route("/book/<int:id>", methods = ["GET"])
@login_required
def book_detail(id):
    user_id = session["user_id"]
    db = get_db()

    cursor = db.execute("SELECT id, title, current_pages, total_pages, pace, finish_date FROM books WHERE id = ? AND user_id = ?", (id, user_id))
    book = cursor.fetchone()

    quotes = db.execute("SELECT quote_text,page_number,note FROM quote WHERE book_id =?", (id,)).fetchall()


    book_data = dict(book)
    book_data["progress"] = round((book["current_pages"] / book["total_pages"]) * 100)

    return render_template("book_detail.html", book=book_data, quotes=quotes)


@app.route("/book/<int:id>/add_quote", methods=["GET", "POST"])
@login_required
def add_quote(id):
    if request.method == "POST":

        note = request.form.get("note")
        quote_text = request.form.get("quote_text")

        try:
            page_number = int(request.form.get("page_number"))
        except (ValueError,TypeError):
            flash("Page number must be a valid number")
            return redirect("/add_quote")
        if not quote_text:
            flash("Quote cannot be blank")
            return redirect(f"/book/{id}/add_quote")

        db = get_db()

        user_id = session["user_id"]

        db.execute("INSERT INTO quote (quote_text,page_number,note,book_id) VALUES(?,?,?,?)",(quote_text,page_number,note,id))

        db.commit()
        db.close()


        return redirect(f"/book/{id}")
    else:
        return render_template("add_quote.html", book_id=id)




if __name__ == "__main__":
    app.run(debug=True)


