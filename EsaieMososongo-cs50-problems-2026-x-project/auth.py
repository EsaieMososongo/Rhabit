from flask import Flask 




app = Flask(__name__)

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


@app.route("/")

@app.route("/signup",methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # check if any fields have been left blank
        if not username:
            return "username left blank", 400
        if not password:
            return "password left blank", 400
        if not confirmation: # check if confirmation is left blank
            return "username left blank", 400
        if password != confirmation:    # check if password equal confirmation
            return "Password must match", 400

        # hash the password
        hash_password = generate_password_hash(password)

        # add the user to the database and check if username already exist
        try:
            db = get_db()
            db.execute("INSERT INTO USERS (username, hash_password) VALUES (?,?)", (username,hash_password))

            db.commit()
            db.close()
        except sqlite3.IntegrityError:

            # unique constraint failed, meaning username already exists
            return "Username already taken", 400


        return redirect("/login")

        #Get just show the form
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear() # wipe any old session first
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

    # did the user type a username? if error and render template
        if not username:
            return "Must provide username", 400
    # did the user type a password? if error
        if not password:
            return "Must provide a password", 400
    # get username from database does it match?
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        db.close()

    # if the password or username doesn't match the user
        if user is None or not check_password_hash(user["hash_password"], password):
            return "Invalid username or password", 403
    #else all good allow the user to login and stamp their session
        session["user_id"] = user["id"]

        return redirect("/dashboard")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear() # clears session and logs them out
    return redirect("/login")

