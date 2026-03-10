import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import json
import plotly.express as px
from database import DatabaseManager
from complaint_handler import ComplaintHandlerClass
from utils import Utils

class AdminPanelClass:
    """
    Renders the Admin Dashboard.
    """
    def __init__(self, db_manager: DatabaseManager, complaint_handler: ComplaintHandlerClass, lang='en'):
        self.db = db_manager
        self.handler = complaint_handler
        self.lang = lang

    def _get_text(self, key):
        return Utils.get_translation(key, self.lang)

    def render(self):
        st.title(f"GHMC {self._get_text('dashboard')}")
        
        # Analytics
        total_complaints = self.db.fetch_data("SELECT count(*) as count FROM complaints").iloc[0]['count']
        pending = self.db.fetch_data("SELECT count(*) as count FROM complaints WHERE status != 'Resolved'").iloc[0]['count']
        
        k1, k2, k3 = st.columns(3)
        k1.metric("Total Grievances", total_complaints)
        k2.metric("Pending", pending)
        k3.metric("Resolved", total_complaints - pending)

        tab1, tab2, tab3 = st.tabs(["Map View", "Grievance List", "Analytics"])
        
        with tab1:
            try:
                base_map = folium.Map(location=[17.40, 78.45], zoom_start=11)
                
                # Add Ward Boundaries
                try:
                    with open('ghmc_wards.geojson') as f:
                        geojson_data = json.load(f)
                    folium.GeoJson(geojson_data, name="Wards").add_to(base_map)
                except FileNotFoundError:
                    st.warning("GeoJSON file missing. Map boundaries not shown.")

                # Add Markers with Clustering
                from folium.plugins import MarkerCluster
                marker_cluster = MarkerCluster().add_to(base_map)
                
                complaints = self.db.fetch_data("SELECT * FROM complaints WHERE status != 'Resolved'")
                for _, row in complaints.iterrows():
                    color = 'red' if row['urgency'] == 'Critical' else 'orange' if row['urgency'] == 'High' else 'blue'
                    
                    # Create elaborate popup
                    popup_html = f"""
                    <b>Ticket:</b> {row['ticket_id']}<br>
                    <b>Category:</b> {row['category']}<br>
                    <b>Desc:</b> {row['text'][:50]}...
                    """
                    
                    folium.Marker(
                        [row['latitude'], row['longitude']],
                        popup=folium.Popup(popup_html, max_width=200),
                        icon=folium.Icon(color=color)
                    ).add_to(marker_cluster)

                st_folium(base_map, use_container_width=True, height=600, key="admin_map_view")
            except Exception as e:
                st.error(f"Map Error: {e}")

        with tab2:
            st.subheader("Manage Grievances")
            filter_status = st.selectbox("Filter Status", ["All", "New", "Pending", "Resolved"])
            query = "SELECT * FROM complaints"
            if filter_status != "All":
                query += f" WHERE status='{filter_status}'"
            
            df = self.db.fetch_data(query)
            
            for i, row in df.iterrows():
                with st.expander(f"{row['ticket_id']} - {row['category']} ({row['status']})"):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        # Translation logic for admin viewing
                        display_text = row['text']
                        if self.lang != 'en':
                            display_text = Utils.translate_text(row['text'], Utils.get_translation(self.lang)) 
                            
                        st.write(f"**Description:** {display_text}")
                        if 'address' in row and row['address']:
                            st.write(f"**Address:** {row['address']}")
                        st.write(f"**AI Dept/Urgency:** {row['department']} | {row['urgency']}")
                        
                        # AI Location Prediction / Verification
                        if st.button("🤖 AI Location Prediction/Verify", key=f"loc_btn_{row['ticket_id']}"):
                            with st.spinner("Analyzing location context..."):
                                analysis = self.handler.analyze_location_consistency(row['text'], row['image_path'], row['latitude'], row['longitude'])
                                st.info(analysis)
                        
                        # Department Assignment
                        dept_options = ["Roads and Buildings", "Sanitation", "Water Supply", "Electricity", "Parks and Gardens", "General Administration"]
                        current_dept = row['department'] if row['department'] in dept_options else "General Administration"
                        new_dept = st.selectbox("Assign Department", dept_options, index=dept_options.index(current_dept), key=f"dept_{row['ticket_id']}")
                        
                        if st.button("Update Department", key=f"btn_dept_{row['ticket_id']}"):
                            if self.handler.assign_department(row['ticket_id'], new_dept):
                                st.success("Department Assigned!")
                                st.rerun()

                        new_status = st.selectbox("Update Status", ["New", "Pending", "Resolved"], 
                                                key=f"stat_{row['ticket_id']}", index=["New", "Pending", "Resolved"].index(row['status']))
                        if st.button("Update Status", key=f"btn_{row['ticket_id']}"):
                            if self.handler.update_status(row['ticket_id'], new_status):
                                st.success("Status Updated!")
                                st.rerun()
                                
                    with c2:
                        if row['image_path'] and row['image_path'] != 'None':
                            try:
                                st.image(row['image_path'], use_container_width=True)
                            except:
                                st.write("Image not found")
        
        with tab3:
            st.subheader("Analytics")
            if not df.empty:
                # Custom Color Palette
                color_sequence = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#6A0572', '#AB83A1']
                
                c1, c2 = st.columns(2)
                
                with c1:
                    cat_chart = px.pie(df, names='category', title='Complaints by Category', 
                                     color_discrete_sequence=color_sequence, hole=0.4)
                    cat_chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(cat_chart, use_container_width=True)
                
                with c2:
                    status_chart = px.bar(df, x='ward', color='status', title='Complaints by Ward',
                                        color_discrete_map={'New': '#FF6B6B', 'Pending': '#FFD93D', 'Resolved': '#4ECDC4'})
                    status_chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(status_chart, use_container_width=True)
                
                # Time Series (Mockup for now, assuming timestamp exists)
                if 'timestamp' in df.columns:
                     st.write("---")
                     st.caption("Trends over time (Coming Soon)")
