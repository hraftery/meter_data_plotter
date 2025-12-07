import streamlit as st
import numpy as np
import pandas as pd

FULL_HOURS = [f"{hour:02d}:00" for hour in range(24)]
HALF_HOURS = [f"{hour:02d}:30" for hour in range(24)]
FULL_HALF = zip(FULL_HOURS, HALF_HOURS) # [("00:00", "00:30"), ..., ("23:00", "23:30")]
HALF_FULL = zip(HALF_HOURS, FULL_HOURS[1:] + FULL_HOURS[:1]) # [("00:30", "01:30"), ..., ("23:30", "00:00")]
ALL_HOURS = [f"{a}-{b}" for pair in zip(FULL_HALF, HALF_FULL) for a,b in pair]

@st.cache_data
def load_data():
	df = pd.read_csv("data.csv", parse_dates=['date'], dayfirst=True)
	df = df.drop(['nmi', 'quality_method', 'meter_number', 'unit_of_measure'], axis=1)
	df['total'] = df[ALL_HOURS].sum(axis=1)

	#Merge generation and consumption rows
	df_cons = df[df['tariff_description'] == "consumption"]
	df_cons = df_cons.drop('tariff_description', axis=1)
	df_gens = df[df['tariff_description'] == "generation"]
	df_gens = df_gens.drop('tariff_description', axis=1)
	df_gens[ALL_HOURS + ['total']] = df[ALL_HOURS + ['total']].apply(lambda x: -x)
	
	cols = df_cons.columns
	new_cols = []
	for col in cols:
		if col == 'date':
			new_cols.append(col)
		else:
			new_cols.append(col + "_c")
	df_cons.columns = new_cols
	
	cols = df_gens.columns
	new_cols = []
	for col in cols:
		if col == 'date':
			new_cols.append(col)
		else:
			new_cols.append(col + "_g")
	df_gens.columns = new_cols
	
	df = pd.merge(df_cons, df_gens, on='date', how='inner')
	return df

df = load_data()
first_day = df['date'].iloc[0].date()
last_day  = df['date'].iloc[-1].date()

selected_x_range = st.slider(
	"Select a date range",
	min_value=first_day,
	max_value=last_day,
	value=(first_day, last_day),
	format="YYYY-MM-DD"
)

st.line_chart(df.loc[(df['date'] >= pd.Timestamp(selected_x_range[0])) & \
                     (df['date'] <= pd.Timestamp(selected_x_range[1]))], \
              x='date', y=['total_c', 'total_g'], y_label="kWh")


selected_x_date = st.slider(
	"Select a date",
	min_value=first_day,
	max_value=last_day,
	value=first_day,
	format="YYYY-MM-DD"
)

df_cons = df[[s+"_c" for s in ALL_HOURS]].loc[df['date'] == pd.Timestamp(selected_x_date)].T
df_cons.index = ALL_HOURS
df_cons.columns = ['c']
df_gens = df[[s+"_g" for s in ALL_HOURS]].loc[df['date'] == pd.Timestamp(selected_x_date)].T
df_gens.index = ALL_HOURS
df_gens.columns = ['g']
df_day = pd.merge(df_cons, df_gens, left_index=True, right_index=True)

st.line_chart(df_day, y_label="kWh")
