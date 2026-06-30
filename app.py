from flask import Flask,render_template,request,redirect,url_for,flash
from flask_mysqldb import MySQL
app=Flask(__name__)
app.secret_key='edu_pulse_secret_key'
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'studentdb'

mysql = MySQL(app)
@app.route('/')
def index():
    try:
        # Create a cursor to interact with the database
        cur = mySQL.connection.cursor()
        
        # Execute query to fetch all students records
        cur.execute("Select * From students order by id desc")
        data = cur.fetchall()
        
        # Close the connection cursor to free up resources
        cur.close()
        
        # Render index.html with the lists of student records
        return render_template('index.html', students=data)
    except Exception as e:
        # Handle cases where databases is not running or credentials are wrong
        flash(f"Database connection error: {str(e)}. Please check if your MySQL server is running and the database is created.", "danger")
        return render_template('index.html', students=[])

# ---- Route 2: Add new student (Create) ----
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    """
    GET: Display the registration form to add a student
    POST: Processes the form data and inserts a new student into the database.
    """
    if request.method == 'POST':
        # Retrieve form data submitted by the user
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']
        
        try:
            # Create a cursor to perform database insertion
            cur = mySQL.connection.cursor()
            
            # Execute a parameterized Insert query to prevent SQL injection
            cur.execute("Insert into students (name, email, course) values (%s, %s, %s)", (name, email, course))
            
            # Commit the transaction to save changes to the database
            mySQL.connection.commit()
            
            # Close the connection cursor
            cur.close()
            
            # Display a success notification
            flash('Student registered successfully!', 'success')
            
            # Redirect back to the dashboard home page
            return redirect(url_for('index'))
        except Exception as e:
            flash(f"Error occurred while inserting students: {str(e)}", "danger")
            return redirect(url_for('index'))
            
    # If the request method is GET, just render the empty add form
    return render_template('add.html')

# ---- Route 3: Edit student Details (update) ----
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    """
    GET: Fetches the student details by ID and renders them inside the form.
    POST: updates the student details in the database using the submitted form.
    """
    try:
        cur = mySQL.connection.cursor()
        if request.method == 'POST':
            # Retrieve updated from details
            cur.execute("update students set name = %s, email = %s, course = %s where id = %s", (name, email, course, id))
            mySQL.connection.commit()
            cur.close()
            flash('Student details updated successfully!', 'success')
            return redirect(url_for('index'))
        else:
            # Execute select query to fetch student details by Id
            cur.execute("select * from students where id = %s", (id,))
            student_data = cur.fetchone()
            cur.close()
            
            # Render the edit form, passing the student details to pre-populate inputs
            return render_template('edit.html', student=student_data)
    except Exception as e:
        flash(f"Error occurred: {str(e)}", "danger")
        return redirect(url_for('index'))

# ---- Route 4: Delete Student (Delete) ----
@app.route('/delete/<int:id>', methods=['GET'])
def delete_student(id):
    """
    Deletes the student matching the provided ID and redirects to the home page.
    """
    try:
        cur = mySQL.connection.cursor()
        
        # Execute parameterized Delete query
        cur.execute("Delete from students where id = %s", (id,))
        mySQL.connection.commit()
        cur.close()
        flash('Student record deleted successfully!', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f"Error deleting record: {str(e)}", "danger")
        return redirect(url_for('index'))

# Run the flask app
if __name__ == '__main__':
    # Set debug to True for auto-reload on changes
    app.run(debug=True)