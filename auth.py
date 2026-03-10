import streamlit as st
import bcrypt
from database import DatabaseManager
from utils import Utils

class AuthenticationClass:
    """
    Handles User Registration and Validations.
    """
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def hash_password(self, password):
        """Hashes password using bcrypt."""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    def check_password(self, password, hashed):
        """Checks password against hash."""
        try:
            return bcrypt.checkpw(password.encode(), hashed.encode())
        except ValueError:
            return False

    def login_user(self):
        """Displays login form and handles authentication."""
        # Main Container for centering (CSS handled in main.py)
        st.markdown("<h2 style='text-align: center; color: #444;'>Welcome Back</h2>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", key="login_user")
            password = st.text_input("Password", type='password', key="login_pass")
            
            submitted = st.form_submit_button("Login", use_container_width=True)
            
            if submitted:
                if username and password:
                    # Use parameterized query to prevent SQL Injection
                    user = self.db.fetch_data("SELECT * FROM users WHERE username=?", (username,))
                    if not user.empty:
                        stored_password = user.iloc[0]['password']
                        if self.check_password(password, stored_password):
                            st.session_state['logged_in'] = True
                            st.session_state['user'] = user.iloc[0].to_dict()
                            st.session_state['role'] = user.iloc[0]['role']
                            st.success(f"Welcome {user.iloc[0]['name']}")
                            st.rerun()
                        else:
                            st.error("Incorrect Password")
                    else:
                        st.error("User not found")
                else:
                    st.warning("Please fill all fields")

    def register_user(self):
        """Displays registration form and handles user creation."""
        st.markdown("<h2 style='text-align: center; color: #444;'>Create Account</h2>", unsafe_allow_html=True)
        
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            with col1:
                username = st.text_input("Username", key="reg_user")
                name = st.text_input("Full Name", key="reg_name")
            with col2:
                password = st.text_input("Password", type='password', key="reg_pass")
                email = st.text_input("Email", key="reg_email")
                
            role = st.selectbox("Role", ["Citizen", "Admin"], key="reg_role")
            
            submitted = st.form_submit_button("Register", use_container_width=True)
            
            if submitted:
                if username and password and name:
                    hashed_pw = self.hash_password(password)
                    try:
                        query = "INSERT INTO users (username, name, password, email, role) VALUES (?, ?, ?, ?, ?)"
                        self.db.execute_query(query, (username, name, hashed_pw, email, role))
                        st.success("Registration Successful! Please Login.")
                    except Exception as e:
                        st.error(f"Registration Failed: {e}")
                else:
                    st.warning("Please fill required fields")
