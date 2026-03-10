import streamlit as st
import speech_recognition as sr
from complaint_handler import ComplaintHandlerClass
from database import DatabaseManager
from utils import Utils
from datetime import datetime
from st_audiorec import st_audiorec
from streamlit_js_eval import get_geolocation
import folium
from streamlit_folium import st_folium

class CitizenPanelClass:
    """
    Renders the Citizen Dashboard.
    """
    def __init__(self, db_manager: DatabaseManager, complaint_handler: ComplaintHandlerClass, lang='en'):
        self.db = db_manager
        self.handler = complaint_handler
        self.lang = lang

    def _get_text(self, key):
        return Utils.get_translation(key, self.lang)

    def record_voice(self):
        """Records voice (Server-side/Local fallback). In web deployment this often requires JS."""
        r = sr.Recognizer()
        with sr.Microphone() as source:
            st.info("Listening...")
            audio = r.listen(source)
            try:
                text = r.recognize_google(audio)
                return text
            except:
                st.warning("Could not understand audio")
                return ""

    def render(self, user):
        # Lazy imports
        from st_audiorec import st_audiorec
        from streamlit_js_eval import get_geolocation
        import folium
        from streamlit_folium import st_folium
        from geopy.geocoders import Nominatim

        st.title(f"{self._get_text('welcome')}, {user['name']}")
        
        # Initialize session state
        if 'desc_text' not in st.session_state:
            st.session_state['desc_text'] = ""
        if 'lat' not in st.session_state:
            st.session_state['lat'] = 0.0
        if 'long' not in st.session_state:
            st.session_state['long'] = 0.0
            
        tab1, tab2 = st.tabs([self._get_text('new_complaint'), self._get_text('my_complaints')])
        
        with tab1:
            # Voice Complaint Section
            st.subheader("🎙️ Voice Complaint (Any Language)")
            wav_audio_data = st_audiorec()
            
            if wav_audio_data is not None:
                if 'last_audio' not in st.session_state or st.session_state['last_audio'] != wav_audio_data:
                    with st.spinner("Processing Voice & Translating..."):
                        temp_audio = f"temp_audio_{user['username']}.wav"
                        with open(temp_audio, "wb") as f:
                            f.write(wav_audio_data)
                        
                        transcription, translation = self.handler.process_voice_complaint(temp_audio)
                        if transcription:
                            st.info(f"Original: {transcription}")
                            st.success(f"Translated (English): {translation}")
                            st.session_state['desc_text'] = translation 
                            st.session_state['last_audio'] = wav_audio_data 
                        
            # File Uploader
            uploaded_file = st.file_uploader(self._get_text('upload_photo'), type=['jpg', 'png', 'jpeg'])
            
            if uploaded_file:
                st.image(uploaded_file, caption="Preview", width=200)
                if st.button("✨ Analyze Image & Auto-Fill Description"):
                    with st.spinner("Analyzing Image..."):
                        temp_img_path = Utils.save_uploaded_file(uploaded_file)
                        img_desc = self.handler.describe_image(temp_img_path)
                        if img_desc:
                            st.session_state['desc_text'] = img_desc
                            st.success("Image Analyzed!")
                        else:
                            st.warning("Could not analyze image.")
            
            st.write("---")
            st.subheader("Step 1: Location Detection")
            
            # Location Method Selector
            loc_method = st.radio("Choose Location Method:", ["Auto-GPS", "Manual Search"], horizontal=True)
            
            if loc_method == "Auto-GPS":
                st.info("Enable GPS below to find your location.")
                loc_button = st.checkbox("Get My Live Location via GPS", key="get_location_strict")
                if loc_button:
                    loc = get_geolocation()
                    if loc:
                        st.session_state['lat'] = loc['coords']['latitude']
                        st.session_state['long'] = loc['coords']['longitude']
                        # Try reverse geocode
                        try:
                            geolocator = Nominatim(user_agent="ghmc_grievance_portal")
                            location = geolocator.reverse((loc['coords']['latitude'], loc['coords']['longitude']), language='en')
                            if location:
                                st.session_state['address_text'] = location.address
                            else:
                                st.session_state['address_text'] = f"GPS Coordinates: {loc['coords']['latitude']}, {loc['coords']['longitude']}"
                        except:
                            st.session_state['address_text'] = f"GPS Coordinates: {loc['coords']['latitude']}, {loc['coords']['longitude']}"
            else:
                st.info("Enter your area name or address (e.g., 'Charminar, Hyderabad').")
                col_search1, col_search2 = st.columns([3, 1])
                with col_search1:
                    manual_address = st.text_input("Enter Address", key="manual_addr_input")
                with col_search2:
                    st.write("") # Spacer
                    st.write("") # Spacer
                    search_btn = st.button("Search Location")

                if search_btn and manual_address:
                    with st.spinner("Searching..."):
                        try:
                            geolocator = Nominatim(user_agent="ghmc_grievance_portal")
                            location = geolocator.geocode(manual_address)
                            if location:
                                st.session_state['lat'] = location.latitude
                                st.session_state['long'] = location.longitude
                                st.session_state['address_text'] = location.address
                                st.success(f"📍 Found: {location.address}")
                            else:
                                st.error("Address not found. Please try a different query.")
                        except Exception as e:
                            st.error(f"Search Error: {e}")

            # Map Display
            center_lat = st.session_state['lat'] if st.session_state['lat'] != 0.0 else 17.3850
            center_long = st.session_state['long'] if st.session_state['long'] != 0.0 else 78.4867
            
            m = folium.Map(location=[center_lat, center_long], zoom_start=15)
            
            if st.session_state['lat'] != 0.0:
                folium.Marker(
                    [st.session_state['lat'], st.session_state['long']], 
                    popup="Selected Location",
                    tooltip="Your Location",
                    icon=folium.Icon(color="red", icon="info-sign")
                ).add_to(m)
            
            m.add_child(folium.LatLngPopup())
            
            st.caption("Tip: You can also CLICK on the map to fine-tune your location.")
            map_data = st_folium(m, height=300, width="100%", key="grievance_map")
            
            if map_data and map_data.get("last_clicked"):
                clicked_lat = map_data["last_clicked"]["lat"]
                clicked_lng = map_data["last_clicked"]["lng"]
                if abs(st.session_state['lat'] - clicked_lat) > 0.0001 or abs(st.session_state['long'] - clicked_lng) > 0.0001:
                     st.session_state['lat'] = clicked_lat
                     st.session_state['long'] = clicked_lng
                     try:
                        geolocator = Nominatim(user_agent="ghmc_grievance_portal")
                        location = geolocator.reverse((clicked_lat, clicked_lng), language='en')
                        if location:
                            st.session_state['address_text'] = location.address
                        else:
                            st.session_state['address_text'] = f"Map Pin: {clicked_lat:.6f}, {clicked_lng:.6f}"
                     except:
                        st.session_state['address_text'] = f"Map Pin: {clicked_lat:.6f}, {clicked_lng:.6f}"
                     st.rerun()
            
            lat = st.session_state['lat']
            long = st.session_state['long']
            
            if lat != 0.0:
                addr_text = st.session_state.get('address_text', f"Lat: {lat:.6f}, Long: {long:.6f}")
                st.success(f"✅ Position Locked: {addr_text}")
                
                st.write("---")
                st.subheader("Step 2: Submit Details")
                
                # Interactive Form Container
                with st.container():
                    with st.form("complaint_form"):
                        st.markdown("### 📝 Grievance Details")
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            desc = st.text_area(self._get_text('description'), key="desc_text", help="Describe the issue.")
                        
                        with col2:
                             st.info("Attach proof if available")
                             # (Image upload is above, but contextually this text helps)

                        phone = st.text_input("Phone Number", placeholder="10-digit mobile number")

                        submitted = st.form_submit_button(self._get_text('submit_grievance'))
                        
                        if submitted:
                            if not desc:
                                st.error("⚠️ Description is required.")
                            elif len(phone) != 10:
                                st.error("⚠️ Valid 10-digit phone number is required.")
                            else:
                                img_path = None
                                if uploaded_file:
                                     img_path = Utils.save_uploaded_file(uploaded_file)
                                
                                success, ticket = self.handler.submit_complaint(
                                    user['username'], desc, addr_text, img_path, lat, long, phone
                                )
                                if success:
                                    # st.balloons() - Removed as per user request
                                    st.success(f"🎉 Complaint Submitted Successfully! \n\n **Ticket ID:** `{ticket}`")
                                    st.info("You can track the status in the 'My Grievances' tab.")
                                else:
                                    st.error("❌ Submission Failed. Please try again.")
            else:
                st.warning("⚠️ Please lock your location above to proceed to submission.")

        with tab2:
            st.subheader(self._get_text('my_complaints'))
            data = self.db.fetch_data(f"SELECT ticket_id, category, status, timestamp, department FROM complaints WHERE username='{user['username']}'")
            if not data.empty:
                st.dataframe(data)
            else:
                st.info("No complaints found.")
