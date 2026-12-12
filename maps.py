from pathlib import Path
import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parent
figure_dir = ROOT / "figures"
figure_dir.mkdir(exist_ok=True)
places_counties = pd.read_csv(ROOT / "data/places_county_2025.csv", dtype={"CountyFIPS": str})
places_counties.loc[places_counties.CountyFIPS.eq("35013"),"CountyName"] = "Doña Ana"
places_counties[["lon","lat"]] = places_counties.Geolocation.str.extract(r"POINT\s*\(([-.\d]+) ([-.\d]+)\)").astype(float)
places_counties = places_counties.dropna(subset=["OBESITY_AdjPrev","DIABETES_AdjPrev","CHD_AdjPrev"])
assert places_counties[["lon","lat"]].notna().all().all()
county_income = pd.read_csv(ROOT / "data/merged_county_data.csv", dtype={"fips": str})
income_map_states = ["AL","GA","LA","MS","SC","SD","TX"]
income_map_counties = places_counties[places_counties.StateAbbr.isin(income_map_states)].merge(county_income[["fips","median_income"]],
        left_on="CountyFIPS",right_on="fips",validate="one_to_one")
assert (len(places_counties),len(income_map_counties)) == (2956,736)

def save_county_map(counties, color_column, title, map_name):
    counties = counties.sort_values(["StateDesc","CountyName"])
    labels = {"StateDesc":"State","OBESITY_AdjPrev":"Obesity (%)",
              "DIABETES_AdjPrev":"Diabetes (%)","CHD_AdjPrev":"CHD (%)",
              "median_income":"Income (2023 dollars)"}
    hover_fields = {"lon":False,"lat":False,"OBESITY_AdjPrev":":.1f","DIABETES_AdjPrev":":.1f","CHD_AdjPrev":":.1f"}
    showing_income = color_column == "median_income"
    if showing_income:
        hover_fields[color_column] = ":$,.0f"
    county_map = px.scatter_geo(counties,lat="lat",lon="lon",scope="usa",animation_frame="StateDesc",
          size="OBESITY_AdjPrev",color=color_column,hover_name="CountyName",hover_data=hover_fields,
          labels=labels,range_color=(counties[color_column].min(),counties[color_column].max()),
          color_continuous_scale="YlOrRd",size_max=15)
    county_map.update_geos(fitbounds="locations",visible=False)
    county_map.update_layout(title=dict(text=title,font_size=15),margin=dict(l=5,r=5,t=55,b=20),
          coloraxis_colorbar=dict(orientation="h",y=1,thickness=10,len=.86,
          title="",tickprefix="$" if showing_income else "",ticksuffix="" if showing_income else "%"))
    county_map.layout.updatemenus = ()
    state_slider = county_map.layout.sliders[0]
    state_slider.update(x=0, len=1)
    county_map.write_html(figure_dir / f"{map_name}_map.html", auto_play=False)

save_county_map(places_counties,"DIABETES_AdjPrev","Diabetes prevalence (%)","diabetes")
save_county_map(places_counties,"CHD_AdjPrev","Coronary heart disease prevalence (%)","chd")
save_county_map(income_map_counties,"median_income","Median household income (2023 dollars)","income")
