# Rhabit
#### video: https://www.youtube.com/watch?v=THNJiNKlkoQ

#### Description
Rhabit is a book page tracking web app helping readers to visualize when they will finish reading a book based on their reading frequency.

# The problem:
As a reader myself, I find it hard to keep up with the books that I'm reading. I have goals to read multiple books but I come short because I manage my time poorly. A thing that always frustrated me was not knowing when I'd finish a book.I'd start reading and have no sense of whether it would take me two weeks or two months. That uncertainty made it hard to stay motivated or plan what to read next. I do really well when there is contraints and deadlines. I wanted an app that would look at where I am in a book, how much I read each day, and just tell me, you'll finish this on this date. That way I have the motivation to finish the book that OI'm reading. That's the core idea behind Rhabit. No guessing, no vague progress bars,just a real date based on your actual reading habits. Another that I found frustrating was not being able to captured ideas from my books. I'll read something just a real date based on your actual reading habits. I'll read something important but not being able to captured that idea right away. Including the quotes section in this project was simply to solve that frustration.

# How the finish date works:
The math behind how the finish date determined is very simple. Let's say you're on page 160 of a 527 page book and you read 30 pages a day. First the app figures out how many pages you have left, 527 minus 160 gives you 367 pages remaining. Then it divides that by your daily pace, 367 divided by 30 is 12.2 days. Since you can't read a fraction of a day, the app rounds up to 13 days using Python's math.ceil() function. Then it takes today's date and adds 13 days to get your finish date. That's pretty much how it is determined. Every time you update your progress, the app runs that same calculation with your new page number and gives you a fresh finish date.

#### Features
# User authentication(signup,login, logout)
Rhabit requires users to create an account before they can track any books. When a user signs up, their password is never stored directly, instead the app uses Werkzeug's generate_password_hash to convert it into a hash before saving it to the database. Once the user is logged in, check_password_hash compares what they typed against the stored hash. This means even if someone got access to the database, they couldn't read anyone's password.Which is great for security of the data. Sessions are used to keep the user logged in across pages, and every route that requires login is protected with a login_required decorator that redirects you to login if you're not authenticated.

# Add book: with a custom daily reading pace

When a user creates the account, everything will obviuously be empty. A user will then need to add a book. Under the add book section, they can enter the title, total pages, what page they're currently on, and how many pages they plan to read per day. The app immediately calculates two things: a pace label and a finish date. The pace label categorizes their reading speed: under 25 pages a day is slow, 25 to 119 is medium, and 120 or above is aggressive. These categories were chosen based on what most readers would consider a casual versus intensive reading pace. All of this gets saved to the database so the dashboard can display it instantly.

# Automatic finish-date calculation based on your pace

This is the core feature of Rhabit. The app takes the pages remaining (total minus current), divides by pages per day, rounds up using math.ceil() so it never underpromises, then adds that many days to today's date using Python's timedelta. The result is stored as a formatted string in the database. Every time the user updates their progress, this entire calculation runs again with the new page number, so the finish date always reflects where they actually are in the book

# Dashboard: showing all books with progress bars

The dashboard is the first thing a logged-in user sees. It pulls all the books belonging to that user from the database, filtered by user_id so users only ever see their own books and displays each one as a Bootstrap card. Each card shows the book title, a progress bar showing percentage complete, a colored pace badge (green for slow, yellow for medium, red for aggressive), the current and total page count, and the projected finish date. From the dashboard the user can click into any book to see its detail page.

# Update reading progress: recalculates your finish

As you know reading days can vary, some days you read more, some days less. The update progress feature lets users tell the app what page they're on now, and the app immediately recalculates the finish date based on that new starting point. It queries the database for the book's total pages and pages per day, runs the same finish date math as when the book was added, and saves the updated values back. This keeps the finish date accurate as the user's actual reading progresses.


# Save and organize quotes per book, with optional notes

I read some books but I find hard to capture certain ideas. The quotes feature solve exactly that problem. Users can save passages from their books directly in the app. Each quote is linked to a specific book through a book_id foreign key in the quote table. Users can save the quote text, the page number it came from, and an optional personal note. On the book detail page, all quotes for that book are displayed in their own cards using Bootstrap's blockquote styling. This I think is my favorite part of the project because it turns Rhabit from a pure tracker into a personal reading journal and sort of a place to collect the ideas and sentences that matter to you

#### How to Run
1. Install dependencies: pip install flask flask-session werkzeug
2. Run: flask run

#### Acknowledgements
- [Bootstrap 5.3](https://getbootstrap.com) — CSS framework used for navbar, cards, progress bars, and badges
- [CS50 Finance](https://cs50.harvard.edu/x/2024/psets/9/finance/) — login_required decorator pattern adapted from CS50 problem set

#### Files
- app.py — all routes and backend logic
- library.db — SQLite database
- templates/layout.html — base template
- templates/dashboard.html — shows all books
- templates/book_detail.html — single book + quotes
- templates/add_book.html — add a new book
- templates/add_quote.html — save a quote
- templates/update_progress.html — update current page
- templates/login.html — login page
- templates/signup.html — signup page

#### How it works
- First, get user sign up for an account
- After logging in, the user adds a book they're currently reading, along with their total pages, current page, and how many pages per day they plan to read
- The app calculates a pace label(slow,medium,aggressive) and a porjected  finish date, then saves the book to the dashboard
- The dashboard displays all the user's books as cards, each with a progess bar, pace badge , and finish date
- Clicking into a book shows its detail page, where the user can update their current page(which recalculates the finish date) or add quote with a page number and optional note


#### Design decisions
#  Why did users type their own pages per did users type their own pages per-day instead of locking in fixed slow/medium/aggressive options?

I let users type their own pages per day instead lockking a preset categories, because "slwo" and "fast"  are too subjective; someone who reads 10 pages a day might call slow, while someone else moght call it fast. Letting users enter their own number removes that ambighuity, and the app applies a consistent, genenral definition of slow, medium  and aggressive behind the scenes.


# Quotes stored in a separete table instead of insisde the books table?
A book can have many quotes, but a quote only belongs to one book, that's a one to many relationship. Storing quotes in their own table with a "book_id foreign key keeps each book's rown small lets me query quotes for a specific book without touching the rest of the book's data.
