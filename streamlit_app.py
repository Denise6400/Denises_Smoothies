import streamlit as st
from snowflake.snowpark.functions import col
cnx = st.connection("snowflake")
session = cnx.session()
my_dataframe = session.table('smoothies.public.fruit_options').select(col('FRUIT_NAME'),col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, use_container_width=True)
#st.stop()
import requests  
smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")  

                     
st.title("🥤 Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

session = st.connection("snowflake").session()
fruit_rows = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select("FRUIT_NAME", "SEARCH_ON")
    .collect()
)

api_names = {
    row["FRUIT_NAME"]: row["SEARCH_ON"] or row["FRUIT_NAME"]
    for row in fruit_rows
}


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

def check_fruit_limit():
    selected = st.session_state["smoothie_fruits"]
    if len(selected) > 5:
        st.session_state["smoothie_fruits"] = selected[:5]
        st.session_state["show_fruit_limit_warning"] = True


ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    list(api_names),
    key="smoothie_fruits",
    on_change=check_fruit_limit,
)

if st.session_state.pop("show_fruit_limit_warning", False):
    st.warning("You can choose up to 5 fruits. Remove one before adding another.")

for fruit_chosen in ingredients_list:
    st.subheader(f"{fruit_chosen} Nutrition Information")
    api_name = api_names.get(fruit_chosen, fruit_chosen)
    api_name = api_names.get(fruit_chosen, fruit_chosen)
    st.write(f"The search value for {fruit_chosen} is {api_name}.")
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


