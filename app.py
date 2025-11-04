import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_session import Session
import bcrypt
from datetime import datetime
from db_config import get_db_connection, get_db_cursor

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

def login_required(f):
    """Decorator to require login for routes"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def admin_required(f):
    """Decorator to require admin role"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@app.route('/')
def index():
    """Home page redirects to login or dashboard"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')
        
        conn = get_db_connection()
        cur = get_db_cursor(conn)
        
        try:
            cur.execute("SELECT login_id FROM login WHERE username = %s OR email = %s", (username, email))
            if cur.fetchone():
                flash('Username or email already exists.', 'danger')
                return render_template('register.html')
            
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            cur.execute("""
                INSERT INTO login (username, password, email, role, status)
                VALUES (%s, %s, %s, 'user', 'active')
            """, (username, hashed_password, email))
            
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            conn.rollback()
            flash(f'Registration failed: {str(e)}', 'danger')
        finally:
            cur.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return render_template('login.html')
        
        conn = get_db_connection()
        cur = get_db_cursor(conn)
        
        try:
            cur.execute("""
                SELECT login_id, username, password, email, role, status
                FROM login WHERE username = %s
            """, (username,))
            
            user = cur.fetchone()
            
            if not user:
                flash('Invalid username or password.', 'danger')
                return render_template('login.html')
            
            if user['status'] != 'active':
                flash('Your account is inactive. Please contact admin.', 'danger')
                return render_template('login.html')
            
            if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                session['user_id'] = user['login_id']
                session['username'] = user['username']
                session['email'] = user['email']
                session['role'] = user['role']
                
                cur.execute("""
                    UPDATE login SET last_login = %s WHERE login_id = %s
                """, (datetime.now(), user['login_id']))
                conn.commit()
                
                flash(f'Welcome back, {user["username"]}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'danger')
                
        except Exception as e:
            flash(f'Login failed: {str(e)}', 'danger')
        finally:
            cur.close()
            conn.close()
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User or admin dashboard"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        if session.get('role') == 'admin':
            cur.execute("""
                SELECT a.*, l.username,
                       STRING_AGG(g.group_name, ', ') as groups
                FROM addresses a
                LEFT JOIN login l ON a.user_id = l.login_id
                LEFT JOIN address_to_groups atg ON a.address_id = atg.address_id
                LEFT JOIN groups g ON atg.group_id = g.group_id
                GROUP BY a.address_id, l.username
                ORDER BY a.created_at DESC
            """)
        else:
            cur.execute("""
                SELECT a.*,
                       STRING_AGG(g.group_name, ', ') as groups
                FROM addresses a
                LEFT JOIN address_to_groups atg ON a.address_id = atg.address_id
                LEFT JOIN groups g ON atg.group_id = g.group_id
                WHERE a.user_id = %s
                GROUP BY a.address_id
                ORDER BY a.created_at DESC
            """, (session['user_id'],))
        
        addresses = cur.fetchall()
        
        cur.execute("SELECT * FROM groups ORDER BY group_name")
        groups = cur.fetchall()
        
        return render_template('dashboard.html', addresses=addresses, groups=groups)
        
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'danger')
        return render_template('dashboard.html', addresses=[], groups=[])
    finally:
        cur.close()
        conn.close()

@app.route('/add_address', methods=['GET', 'POST'])
@login_required
def add_address():
    """Add new address"""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        company = request.form.get('company', '').strip()
        department = request.form.get('department', '').strip()
        job_title = request.form.get('job_title', '').strip()
        street = request.form.get('street', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        zip_code = request.form.get('zip', '').strip()
        country = request.form.get('country', '').strip()
        facebook_link = request.form.get('facebook_link', '').strip()
        instagram_link = request.form.get('instagram_link', '').strip()
        linkedin_link = request.form.get('linkedin_link', '').strip()
        nickname = request.form.get('nickname', '').strip()
        notes = request.form.get('notes', '').strip()
        group_ids = request.form.getlist('groups')
        
        if not full_name:
            flash('Full name is required.', 'danger')
            return redirect(url_for('add_address'))
        
        conn = get_db_connection()
        cur = get_db_cursor(conn)
        
        try:
            cur.execute("""
                INSERT INTO addresses (user_id, full_name, phone, email, company, department, 
                                      job_title, street, city, state, zip, country, 
                                      facebook_link, instagram_link, linkedin_link, nickname, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING address_id
            """, (session['user_id'], full_name, phone, email, company, department, 
                  job_title, street, city, state, zip_code, country, 
                  facebook_link, instagram_link, linkedin_link, nickname, notes))
            
            address_id = cur.fetchone()['address_id']
            
            for group_id in group_ids:
                if group_id:
                    cur.execute("""
                        INSERT INTO address_to_groups (address_id, group_id)
                        VALUES (%s, %s)
                        ON CONFLICT (address_id, group_id) DO NOTHING
                    """, (address_id, int(group_id)))
            
            conn.commit()
            flash('Address added successfully!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            conn.rollback()
            flash(f'Error adding address: {str(e)}', 'danger')
        finally:
            cur.close()
            conn.close()
    
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    cur.execute("SELECT * FROM groups ORDER BY group_name")
    groups = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('add_address.html', groups=groups)

@app.route('/edit_address/<int:address_id>', methods=['GET', 'POST'])
@login_required
def edit_address(address_id):
    """Edit existing address"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        if session.get('role') == 'admin':
            cur.execute("SELECT * FROM addresses WHERE address_id = %s", (address_id,))
        else:
            cur.execute("""
                SELECT * FROM addresses 
                WHERE address_id = %s AND user_id = %s
            """, (address_id, session['user_id']))
        
        address = cur.fetchone()
        
        if not address:
            flash('Address not found or access denied.', 'danger')
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            full_name = request.form.get('full_name', '').strip()
            phone = request.form.get('phone', '').strip()
            email = request.form.get('email', '').strip()
            company = request.form.get('company', '').strip()
            department = request.form.get('department', '').strip()
            job_title = request.form.get('job_title', '').strip()
            street = request.form.get('street', '').strip()
            city = request.form.get('city', '').strip()
            state = request.form.get('state', '').strip()
            zip_code = request.form.get('zip', '').strip()
            country = request.form.get('country', '').strip()
            facebook_link = request.form.get('facebook_link', '').strip()
            instagram_link = request.form.get('instagram_link', '').strip()
            linkedin_link = request.form.get('linkedin_link', '').strip()
            nickname = request.form.get('nickname', '').strip()
            notes = request.form.get('notes', '').strip()
            group_ids = request.form.getlist('groups')
            
            if not full_name:
                flash('Full name is required.', 'danger')
                return redirect(url_for('edit_address', address_id=address_id))
            
            cur.execute("""
                UPDATE addresses
                SET full_name = %s, phone = %s, email = %s, company = %s, 
                    department = %s, job_title = %s, street = %s, city = %s, 
                    state = %s, zip = %s, country = %s, facebook_link = %s, 
                    instagram_link = %s, linkedin_link = %s, nickname = %s, notes = %s,
                    updated_at = %s
                WHERE address_id = %s
            """, (full_name, phone, email, company, department, job_title, 
                  street, city, state, zip_code, country, facebook_link, 
                  instagram_link, linkedin_link, nickname, notes, datetime.now(), address_id))
            
            cur.execute("DELETE FROM address_to_groups WHERE address_id = %s", (address_id,))
            
            for group_id in group_ids:
                if group_id:
                    cur.execute("""
                        INSERT INTO address_to_groups (address_id, group_id)
                        VALUES (%s, %s)
                        ON CONFLICT (address_id, group_id) DO NOTHING
                    """, (address_id, int(group_id)))
            
            conn.commit()
            flash('Address updated successfully!', 'success')
            return redirect(url_for('dashboard'))
        
        cur.execute("""
            SELECT group_id FROM address_to_groups WHERE address_id = %s
        """, (address_id,))
        assigned_groups = [row['group_id'] for row in cur.fetchall()]
        
        cur.execute("SELECT * FROM groups ORDER BY group_name")
        groups = cur.fetchall()
        
        return render_template('edit_address.html', address=address, groups=groups, 
                             assigned_groups=assigned_groups)
        
    except Exception as e:
        conn.rollback()
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))
    finally:
        cur.close()
        conn.close()

@app.route('/delete_address/<int:address_id>')
@login_required
def delete_address(address_id):
    """Delete address"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        if session.get('role') == 'admin':
            cur.execute("DELETE FROM addresses WHERE address_id = %s", (address_id,))
        else:
            cur.execute("""
                DELETE FROM addresses 
                WHERE address_id = %s AND user_id = %s
            """, (address_id, session['user_id']))
        
        if cur.rowcount > 0:
            conn.commit()
            flash('Address deleted successfully!', 'success')
        else:
            flash('Address not found or access denied.', 'danger')
            
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting address: {str(e)}', 'danger')
    finally:
        cur.close()
        conn.close()
    
    return redirect(url_for('dashboard'))

@app.route('/groups')
@admin_required
def groups():
    """Manage groups (admin only)"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        cur.execute("""
            SELECT g.*, COUNT(atg.address_id) as address_count
            FROM groups g
            LEFT JOIN address_to_groups atg ON g.group_id = atg.group_id
            GROUP BY g.group_id
            ORDER BY g.group_name
        """)
        groups = cur.fetchall()
        
        return render_template('groups.html', groups=groups)
        
    except Exception as e:
        flash(f'Error loading groups: {str(e)}', 'danger')
        return render_template('groups.html', groups=[])
    finally:
        cur.close()
        conn.close()

@app.route('/add_group', methods=['POST'])
@admin_required
def add_group():
    """Add new group (admin only)"""
    group_name = request.form.get('group_name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not group_name:
        flash('Group name is required.', 'danger')
        return redirect(url_for('groups'))
    
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        cur.execute("""
            INSERT INTO groups (group_name, description)
            VALUES (%s, %s)
        """, (group_name, description))
        
        conn.commit()
        flash('Group added successfully!', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error adding group: {str(e)}', 'danger')
    finally:
        cur.close()
        conn.close()
    
    return redirect(url_for('groups'))

@app.route('/edit_group/<int:group_id>', methods=['POST'])
@admin_required
def edit_group(group_id):
    """Edit group (admin only)"""
    group_name = request.form.get('group_name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not group_name:
        flash('Group name is required.', 'danger')
        return redirect(url_for('groups'))
    
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        cur.execute("""
            UPDATE groups
            SET group_name = %s, description = %s
            WHERE group_id = %s
        """, (group_name, description, group_id))
        
        conn.commit()
        flash('Group updated successfully!', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error updating group: {str(e)}', 'danger')
    finally:
        cur.close()
        conn.close()
    
    return redirect(url_for('groups'))

@app.route('/delete_group/<int:group_id>')
@admin_required
def delete_group(group_id):
    """Delete group (admin only)"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    try:
        cur.execute("DELETE FROM groups WHERE group_id = %s", (group_id,))
        conn.commit()
        flash('Group deleted successfully!', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting group: {str(e)}', 'danger')
    finally:
        cur.close()
        conn.close()
    
    return redirect(url_for('groups'))

@app.route('/assign_group', methods=['GET', 'POST'])
@admin_required
def assign_group():
    """Assign addresses to groups (admin only)"""
    conn = get_db_connection()
    cur = get_db_cursor(conn)
    
    if request.method == 'POST':
        address_id = request.form.get('address_id')
        group_ids = request.form.getlist('groups')
        
        if not address_id:
            flash('Please select an address.', 'danger')
            return redirect(url_for('assign_group'))
        
        try:
            cur.execute("DELETE FROM address_to_groups WHERE address_id = %s", (address_id,))
            
            for group_id in group_ids:
                if group_id:
                    cur.execute("""
                        INSERT INTO address_to_groups (address_id, group_id)
                        VALUES (%s, %s)
                        ON CONFLICT (address_id, group_id) DO NOTHING
                    """, (int(address_id), int(group_id)))
            
            conn.commit()
            flash('Groups assigned successfully!', 'success')
            return redirect(url_for('assign_group'))
            
        except Exception as e:
            conn.rollback()
            flash(f'Error assigning groups: {str(e)}', 'danger')
    
    try:
        cur.execute("SELECT * FROM addresses ORDER BY full_name")
        addresses = cur.fetchall()
        
        cur.execute("SELECT * FROM groups ORDER BY group_name")
        groups = cur.fetchall()
        
        selected_address = request.args.get('address_id')
        assigned_groups = []
        
        if selected_address:
            cur.execute("""
                SELECT group_id FROM address_to_groups WHERE address_id = %s
            """, (selected_address,))
            assigned_groups = [row['group_id'] for row in cur.fetchall()]
        
        return render_template('assign_group.html', addresses=addresses, 
                             groups=groups, selected_address=selected_address,
                             assigned_groups=assigned_groups)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('assign_group.html', addresses=[], groups=[])
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
