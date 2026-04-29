import streamlit as st
import pandas as pd
import math
from pathlib import Path

st.set_page_config(
    page_title='GDP dashboard',
    page_icon=':earth_americas:',
)

REGION_MAPPING = {
    'East Asia & Pacific': ['CHN', 'JPN', 'KOR', 'AUS', 'NZL', 'SGP', 'MYS', 'THA', 'IDN', 'PHL', 'VNM', 'HKG', 'TWN', 'MAC', 'MNG', 'PNG', 'FJI', 'SOL', 'VUT', 'WSM', 'TON', 'KIR', 'TUV', 'NRU', 'PLW', 'FSM', 'MHL'],
    'Europe & Central Asia': ['DEU', 'FRA', 'GBR', 'ITA', 'ESP', 'RUS', 'NLD', 'BEL', 'SWE', 'POL', 'AUT', 'CHE', 'TUR', 'NOR', 'IRL', 'DNK', 'FIN', 'CZE', 'PRT', 'GRC', 'ROU', 'HUN', 'UKR', 'SVK', 'BLR', 'BGR', 'HRV', 'SVN', 'LTU', 'LVA', 'EST', 'CYP', 'MLT', 'LUX', 'ISL', 'MNE', 'SRB', 'BIH', 'MKD', 'ALB', 'KOS', 'GEO', 'AZE', 'ARM', 'KAZ', 'UZB', 'KGZ', 'TJK', 'TKM'],
    'North America': ['USA', 'CAN', 'MEX', 'GTM', 'CUB', 'DOM', 'HND', 'SLV', 'NIC', 'CRI', 'PAN', 'JAM', 'HTI', 'PRI', 'TTO', 'BHS', 'BRB', 'ATG', 'DMA', 'GRD', 'LCA', 'VCT', 'KNA', 'ABW', 'AIA', 'BMU', 'CUW', 'CYM', 'MSR', 'SXM', 'TCA', 'VGB', 'VIR'],
    'Latin America & Caribbean': ['BRA', 'ARG', 'COL', 'PER', 'CHL', 'ECU', 'VEN', 'PRY', 'URY', 'BOL', 'CUB', 'DOM', 'GTM', 'HND', 'SLV', 'NIC', 'CRI', 'PAN', 'JAM', 'HTI', 'TTO', 'BHS', 'BRB', 'ATG', 'DMA', 'GRD', 'LCA', 'VCT', 'KNA', 'ABW', 'BMU', 'CUW', 'CYM', 'SXM', 'TCA', 'VGB', 'VIR', 'GUY', 'SUR', 'FRO'],
    'Middle East & North Africa': ['SAU', 'IRN', 'EGY', 'TUR', 'ISR', 'ARE', 'IRQ', 'QAT', 'DZA', 'MAR', 'KWT', 'OMN', 'JOR', 'LBN', 'BHR', 'TUN', 'LBY', 'YEM', 'SYR', 'PSE', 'MLT', 'CYP', 'GIB', 'IRQ', 'IRN', 'ISR', 'JOR', 'KWT', 'LBN', 'LBY', 'MAR', 'OMN', 'QAT', 'SAU', 'SYR', 'TUN', 'TUR', 'ARE', 'YEM', 'PSE', 'DZA', 'BHR', 'EGY', 'IRQ', 'IRN', 'ISR', 'JOR', 'KWT', 'LBN', 'LBY', 'MAR', 'OMN', 'QAT', 'SAU', 'SYR', 'TUN', 'TUR', 'ARE', 'YEM', 'PSE'],
    'South Asia': ['IND', 'PAK', 'BGD', 'LKA', 'NPL', 'AFG', 'BTN', 'MDV', 'IRN'],
    'Sub-Saharan Africa': ['ZAF', 'NGA', 'EGY', 'ETH', 'KEN', 'GHA', 'TZA', 'CMR', 'CIV', 'AGO', 'MUS', 'MOZ', 'RWA', 'BDI', 'BEN', 'BFA', 'BWA', 'CAF', 'TCD', 'COM', 'COG', 'COD', 'DJI', 'GNQ', 'ERI', 'SWZ', 'GAB', 'GMB', 'GNB', 'GIN', 'LBR', 'LSO', 'MDG', 'MWI', 'MLI', 'MRT', 'MYT', 'NAM', 'NER', 'REU', 'RWA', 'ESH', 'SEN', 'SYC', 'SLE', 'SOM', 'SSD', 'STP', 'TGO', 'UGA', 'ZMB', 'ZWE', 'TZA', 'KEN', 'ETH', 'GHA', 'CIV', 'CMR', 'UGA', 'NGA', 'ZAF', 'AGO', 'MUS', 'MOZ', 'RWA', 'BDI', 'BEN', 'BFA', 'BWA', 'CAF', 'TCD', 'COM', 'COG', 'COD', 'DJI', 'GNQ', 'ERI', 'SWZ', 'GAB', 'GMB', 'GNB', 'GIN', 'LBR', 'LSO', 'MDG', 'MWI', 'MLI', 'MRT', 'NAM', 'NER', 'RWA', 'SEN', 'SYC', 'SLE', 'SOM', 'SSD', 'STP', 'TGO', 'UGA', 'ZMB', 'ZWE']
}

def get_region(country_code):
    for region, countries in REGION_MAPPING.items():
        if country_code in countries:
            return region
    return 'Other'

@st.cache_data
def get_gdp_data():
    DATA_FILENAME = Path(__file__).parent/'data/gdp_data.csv'
    raw_gdp_df = pd.read_csv(DATA_FILENAME)

    MIN_YEAR = 1960
    MAX_YEAR = 2022

    country_info = raw_gdp_df[['Country Name', 'Country Code']].copy()
    country_info.columns = ['Country Name', 'Country Code']
    
    gdp_df = raw_gdp_df.melt(
        ['Country Name', 'Country Code'],
        [str(x) for x in range(MIN_YEAR, MAX_YEAR + 1)],
        'Year',
        'GDP',
    )

    gdp_df['Year'] = pd.to_numeric(gdp_df['Year'])
    
    gdp_df['GDP'] = pd.to_numeric(gdp_df['GDP'], errors='coerce')
    
    gdp_df['Region'] = gdp_df['Country Code'].apply(get_region)
    
    return gdp_df, country_info

gdp_df, country_info = get_gdp_data()

st.title(':earth_americas: GDP dashboard')

st.markdown('''
Browse GDP data from the [World Bank Open Data](https://data.worldbank.org/) website. 
Use the filters below to explore the data.
''')

st.divider()

col1, col2 = st.columns([1, 1])

with col1:
    search_query = st.text_input('🔍 Search country by name or code', '')
    
with col2:
    regions = ['All'] + sorted(gdp_df['Region'].unique().tolist())
    selected_region = st.selectbox('🌍 Filter by region', regions, index=0)

st.divider()

min_value = gdp_df['Year'].min()
max_value = gdp_df['Year'].max()

from_year, to_year = st.slider(
    '📅 Select year range',
    min_value=min_value,
    max_value=max_value,
    value=[min_value, max_value])

filtered_countries = country_info

if search_query:
    search_query_lower = search_query.lower()
    filtered_countries = filtered_countries[
        (filtered_countries['Country Name'].str.lower().str.contains(search_query_lower, na=False)) |
        (filtered_countries['Country Code'].str.lower().str.contains(search_query_lower, na=False))
    ]

if selected_region != 'All':
    region_country_codes = gdp_df[gdp_df['Region'] == selected_region]['Country Code'].unique()
    filtered_countries = filtered_countries[
        filtered_countries['Country Code'].isin(region_country_codes)
    ]

country_options = [f"{row['Country Name']} ({row['Country Code']})" 
                   for _, row in filtered_countries.iterrows()]

default_countries = ['Germany (DEU)', 'France (FRA)', 'United Kingdom (GBR)', 
                     'Brazil (BRA)', 'Mexico (MEX)', 'Japan (JPN)']
default_selected = [c for c in default_countries if c in country_options]

selected_country_labels = st.multiselect(
    '📍 Select countries to view',
    country_options,
    default=default_selected if default_selected else country_options[:5] if len(country_options) > 0 else []
)

selected_countries = [label.split('(')[-1].rstrip(')') for label in selected_country_labels]

st.divider()

st.subheader('📊 Current Filter Summary')
summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)

with summary_col1:
    st.metric('Selected Countries', len(selected_countries))

with summary_col2:
    st.metric('Available Countries', len(country_options))

with summary_col3:
    st.metric('Selected Region', selected_region)

with summary_col4:
    st.metric('Year Range', f"{from_year} - {to_year}")

if selected_countries:
    st.info(f"Showing: {', '.join(selected_country_labels[:5])}{'...' if len(selected_country_labels) > 5 else ''}")

st.divider()

if len(country_options) == 0:
    st.error('❌ No countries found. Please adjust your search or region filter.')
elif len(selected_countries) == 0:
    st.warning('⚠️ No countries selected. Please select at least one country from the dropdown above.')
else:
    filtered_gdp_df = gdp_df[
        (gdp_df['Country Code'].isin(selected_countries))
        & (gdp_df['Year'] <= to_year)
        & (from_year <= gdp_df['Year'])
    ]

    filtered_gdp_df = filtered_gdp_df.dropna(subset=['GDP'])

    if len(filtered_gdp_df) == 0:
        st.warning('No GDP data available for the selected countries and year range.')
    else:
        st.header('GDP over time', divider='gray')
        st.line_chart(
            filtered_gdp_df,
            x='Year',
            y='GDP',
            color='Country Code',
        )

        st.divider()

        st.header('YoY GDP Growth Rate', divider='gray')
        
        growth_data = []
        for country in selected_countries:
            country_data = filtered_gdp_df[filtered_gdp_df['Country Code'] == country].sort_values('Year')
            if len(country_data) > 1:
                country_data = country_data.copy()
                country_data['Growth Rate'] = country_data['GDP'].pct_change() * 100
                country_data = country_data.dropna(subset=['Growth Rate'])
                growth_data.append(country_data)
        
        if growth_data:
            growth_df = pd.concat(growth_data, ignore_index=True)
            
            if len(growth_df) > 0:
                st.line_chart(
                    growth_df,
                    x='Year',
                    y='Growth Rate',
                    color='Country Code',
                )
                st.caption('Year-over-Year GDP Growth Rate (%)')
            else:
                st.info('Not enough data to calculate growth rates for the selected period.')
        else:
            st.info('No growth rate data available for the selected countries.')

        st.divider()

        st.header(f'GDP in {to_year}', divider='gray')

        first_year = filtered_gdp_df[filtered_gdp_df['Year'] == from_year]
        last_year = filtered_gdp_df[filtered_gdp_df['Year'] == to_year]

        cols = st.columns(4)

        for i, country in enumerate(selected_countries):
            col = cols[i % len(cols)]
            
            with col:
                country_last_data = last_year[last_year['Country Code'] == country]
                country_first_data = first_year[first_year['Country Code'] == country]
                
                if len(country_last_data) == 0:
                    st.metric(
                        label=f'{country} GDP',
                        value='No data',
                        delta='n/a',
                        delta_color='off'
                    )
                    continue
                
                last_gdp = country_last_data['GDP'].iat[0] / 1000000000
                
                if len(country_first_data) == 0 or math.isnan(country_first_data['GDP'].iat[0]):
                    st.metric(
                        label=f'{country} GDP',
                        value=f'{last_gdp:,.0f}B',
                        delta='n/a',
                        delta_color='off'
                    )
                else:
                    first_gdp = country_first_data['GDP'].iat[0] / 1000000000
                    if math.isnan(first_gdp) or first_gdp == 0:
                        growth = 'n/a'
                        delta_color = 'off'
                    else:
                        growth = f'{last_gdp / first_gdp:,.2f}x'
                        delta_color = 'normal'

                    st.metric(
                        label=f'{country} GDP',
                        value=f'{last_gdp:,.0f}B',
                        delta=growth,
                        delta_color=delta_color
                    )

        st.divider()

        st.header('Data Summary Statistics', divider='gray')
        
        if len(filtered_gdp_df) > 0:
            summary_stats = filtered_gdp_df.groupby('Country Code')['GDP'].agg([
                'count', 'min', 'max', 'mean', 'std'
            ]).round(2)
            
            summary_stats['min'] = summary_stats['min'] / 1000000000
            summary_stats['max'] = summary_stats['max'] / 1000000000
            summary_stats['mean'] = summary_stats['mean'] / 1000000000
            summary_stats['std'] = summary_stats['std'] / 1000000000
            
            summary_stats.columns = ['Data Points', 'Min GDP (B)', 'Max GDP (B)', 'Avg GDP (B)', 'Std Dev (B)']
            
            st.dataframe(summary_stats, width='stretch')
            
            st.caption('Note: All values in billions of USD. Missing values are excluded from calculations.')
