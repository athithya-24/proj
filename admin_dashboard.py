import streamlit as st
from db.database import get_all_bookings

def show():
    st.title("📋 Admin Dashboard")
    st.markdown("View and manage all customer bookings.")
    
    # Refresh button
    if st.button("Refresh Data"):
        st.rerun()
        
    df = get_all_bookings()
    
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        
        # Basic Metrics
        col1, col2 = st.columns(2)
        col1.metric("Total Bookings", len(df))
        col2.metric("Confirmed Status", len(df[df['status']=='Confirmed']))
    else:
        st.info("No bookings found in the database.")