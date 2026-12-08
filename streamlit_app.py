import streamlit as st
from snowflake.snowpark.functions import col
cnx = st.connection("snowflake")
session = cnx.session()

import requests  
smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")  

                     
st.title("🥤 Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

session = st.connection("snowflake").session()
my_dataframe = session.table("smoothies.public.fruit_options").select(
    col("FRUIT_NAME")
)


def submit_order():
    name_on_order = st.session_state["smoothie_name"].strip()
    ingredients_list = st.session_state["smoothie_fruits"]

    if not name_on_order:
        st.warning("Enter a name for the order.")
        return

    ingredients_string = " ".join(ingredients_list) + " "

    my_insert_stmt = """
        INSERT INTO smoothies.public.orders (ingredients, name_on_order)
        VALUES (?, ?)
    """

    session.sql(
        my_insert_stmt,
        params=[ingredients_string, name_on_order],
    ).collect()

    st.session_state["order_confirmation"] = name_on_order
    

name_on_order = st.text_input("Name on Smoothie:", key="smoothie_name")
st.write("The name on your Smoothie will be:", name_on_order)

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe,
    max_selections=5,
    key="smoothie_fruits",
)

api_names = {
    "Apples": "Apple",
    "Blueberries": "Blueberry",
}

for fruit_chosen in ingredients_list:
    st.subheader(f"{fruit_chosen} Nutrition Information")
    api_name = api_names.get(fruit_chosen, fruit_chosen)

    try:
        response = requests.get(
            f"https://my.smoothiefroot.com/api/fruit/{api_name}",
            timeout=10,
        )
        data = response.json()
        if "error" in data:
            st.info(f"No nutrition information available for {fruit_chosen}.")
        else:
            response.raise_for_status()
            st.dataframe(data)
    except (requests.RequestException, ValueError):
        st.warning(f"Could not load nutrition information for {fruit_chosen}.")

if ingredients_list:
    st.button("Submit Order", on_click=submit_order)

confirmed_name = st.session_state.pop("order_confirmation", None)
if confirmed_name:
    st.success(f"Your smoothie is ordered, {confirmed_name}!", icon="✅")


