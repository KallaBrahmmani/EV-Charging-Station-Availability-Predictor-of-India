
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="EV Charging Station Predictor",
    page_icon="⚡",
    layout="wide"
)

# LOAD DATA
@st.cache_data
def load_data():
    df = pd.read_csv("EV_Charging_Cleaned.csv")

    df["no_of_connector"] = pd.to_numeric(
        df["no_of_connector"], errors="coerce"
    ).fillna(0)

    df["latitude"] = pd.to_numeric(
        df["latitude"], errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"], errors="coerce"
    )

    return df

df = load_data()

# TITLE
st.title("⚡ EV Charging Station Availability Dashboard")
st.subheader("India - State and District Wise Analysis")

st.info(
    "Explore EV charging infrastructure by selecting "
    "a state and district. Live charger occupancy is "
    "not available in this dataset."
)

# SIDEBAR FILTERS
st.sidebar.header("🔍 Location Filters")

# STATE SELECTION
states = sorted(
    df.loc[df["state"] != "Unknown", "state"]
    .dropna().unique()
)

selected_state = st.sidebar.selectbox(
    "Select State",
    ["All India"] + list(states)
)

# FILTER BY STATE
if selected_state == "All India":
    state_df = df.copy()
else:
    state_df = df[
        df["state"] == selected_state
    ].copy()

# DISTRICT SELECTION
districts = sorted(
    state_df.loc[
        state_df["district"] != "Unknown", "district"
    ].dropna().unique()
)

selected_districts = st.sidebar.multiselect(
    "Select District(s)",
    districts,
    default=[]
    ,
    help="Leave empty to include all districts."
)

# FILTER BY DISTRICT
if selected_districts:
    filtered_df = state_df[
        state_df["district"].isin(selected_districts)
    ].copy()
else:
    filtered_df = state_df.copy()

# DASHBOARD SUMMARY
st.markdown("## 📊 EV Charging Infrastructure Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Charging Records",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Total Connectors",
    f"{filtered_df['no_of_connector'].sum():,.0f}"
)

col3.metric(
    "Districts Covered",
    filtered_df[
        filtered_df["district"] != "Unknown"
    ]["district"].nunique()
)

col4.metric(
    "Charging Operators",
    filtered_df["cpo_name"].nunique()
)

st.divider()

# LOCATION INFORMATION
st.markdown("## 📍 Selected Location")

st.write("**State:**", selected_state)

if selected_districts:
    st.write(
        "**Selected Districts:**",
        ", ".join(selected_districts)
    )
else:
    st.write("**Districts:** All districts")

# DISTRICT ANALYSIS
st.markdown("## 1. District-wise Charging Records")

district_data = (
    filtered_df[
        filtered_df["district"] != "Unknown"
    ]
    .groupby("district")
    .size()
    .reset_index(name="Charging Records")
    .sort_values("Charging Records", ascending=False)
)

if not district_data.empty:

    fig1 = px.bar(
        district_data,
        x="district",
        y="Charging Records",
        color="Charging Records",
        title="Charging Records by District"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )
else:
    st.warning("No district records available.")

# CHARGER TYPE
st.markdown("## 2. Charger Type Analysis")

charger_data = (
    filtered_df[
        "types_of_chargers_installed_connector"
    ]
    .value_counts()
    .reset_index()
)

charger_data.columns = ["Charger Type", "Records"]

if not charger_data.empty:

    fig2 = px.pie(
        charger_data.head(10),
        names="Charger Type",
        values="Records",
        hole=0.4
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# GOVERNMENT AND PRIVATE
st.markdown("## 3. Government vs Private Stations")

ownership = (
    filtered_df["govt_private"]
    .value_counts()
    .reset_index()
)

ownership.columns = ["Ownership", "Records"]

if not ownership.empty:

    fig3 = px.pie(
        ownership,
        names="Ownership",
        values="Records",
        title="Ownership Distribution"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

# MAP
st.markdown("## 4. EV Charging Station Map")

map_data = filtered_df[
    filtered_df["latitude"].between(6, 38) &
    filtered_df["longitude"].between(68, 98)
].dropna(subset=["latitude", "longitude"])

if not map_data.empty:

    st.map(
        map_data[["latitude", "longitude"]],
        use_container_width=True
    )

    st.caption(
        f"Showing {len(map_data)} records with valid "
        "coordinates in the approximate India region."
    )

else:
    st.warning("No valid map coordinates found.")

# CHARGING STATION SEARCH
st.markdown("## 5. Search EV Charging Stations")

search = st.text_input(
    "Enter district, city or location"
)

station_data = filtered_df.copy()

if search:

    mask = (
        station_data["district"].astype(str).str.contains(
            search, case=False, na=False
        ) |
        station_data["city_village"].astype(str).str.contains(
            search, case=False, na=False
        ) |
        station_data["location"].astype(str).str.contains(
            search, case=False, na=False
        )
    )

    station_data = station_data[mask]

display_columns = [
    "cpo_name",
    "state",
    "district",
    "city_village",
    "location",
    "types_of_chargers_installed_connector",
    "charger_rating",
    "no_of_connector"
]

st.dataframe(
    station_data[display_columns],
    use_container_width=True,
    hide_index=True
)

st.success(
    f"{len(station_data):,} matching charging records displayed!"
)

st.caption(
    "EV Charging Station Project | India"
)
