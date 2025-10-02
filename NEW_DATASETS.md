# New Data Sources - BLS and Census CBP

## Overview

Added two major data sources to the MCP server for comprehensive market analysis:

1. **Bureau of Labor Statistics (BLS)** - Employment and unemployment data
2. **Census County Business Patterns (CBP)** - Business establishments and industry data

## Bureau of Labor Statistics (BLS)

### What It Provides

Employment statistics including:
- Labor force size
- Number of employed persons
- Number of unemployed persons
- Unemployment rate
- Historical time series (up to 10 years)

### MCP Tools

#### `get_employment_statistics`
Get comprehensive employment stats for a location.

```python
# Example
result = await get_employment_statistics(
    location="Santa Clara County, California",
    years=5  # 5 years of historical data
)
```

**Returns:**
```json
{
  "location": "Santa Clara County, CA",
  "fips_code": "06085",
  "labor_force": {
    "latest_value": 1056789,
    "latest_period": "November 2024",
    "unit": "persons",
    "time_series": [...]
  },
  "employed": {...},
  "unemployed": {...},
  "unemployment_rate": {
    "latest_value": 3.2,
    "unit": "percent",
    ...
  }
}
```

#### `get_unemployment_rate`
Get just the unemployment rate with historical data.

```python
result = await get_unemployment_rate(
    location="California",
    years=3
)
```

### Data Coverage

- **Geographic Levels**: County and State
- **Time Period**: Current + up to 10 years historical
- **Update Frequency**: Monthly
- **Source**: BLS Local Area Unemployment Statistics (LAUS)

## Census County Business Patterns (CBP)

### What It Provides

Business and industry statistics including:
- Number of establishments by industry
- Employment by industry
- Annual payroll by industry
- NAICS industry classifications

### MCP Tools

#### `get_business_patterns`
Get all business data for a location.

```python
result = await get_business_patterns(
    location="Santa Clara County, California",
    year=2021,
    naics_code="54"  # Optional: filter by industry
)
```

**Returns:**
```json
{
  "location": "Santa Clara County, CA",
  "year": 2021,
  "total_establishments": 45230,
  "total_employment": 982450,
  "total_payroll": 125600000,
  "industries": [
    {
      "naics_code": "54",
      "naics_label": "Professional, Scientific, and Technical Services",
      "establishments": 12500,
      "employment": 185000,
      "annual_payroll": 28900000
    },
    ...
  ]
}
```

#### `get_industry_breakdown`
Get business data organized by industry sector.

```python
result = await get_industry_breakdown(
    location="Santa Clara County, California",
    year=2021,
    naics_level=2  # 2-digit NAICS codes (sectors)
)
```

**NAICS Levels:**
- `2`: Sector (e.g., 62 = Health Care)
- `3`: Subsector (e.g., 621 = Ambulatory Health Care)
- `4-6`: More detailed classifications

#### `get_top_industries`
Get top N industries ranked by a metric.

```python
result = await get_top_industries(
    location="Santa Clara County, California",
    year=2021,
    top_n=10,
    sort_by="employment"  # or "establishments" or "payroll"
)
```

### Common NAICS Codes

| Code | Industry |
|------|----------|
| 11 | Agriculture, Forestry, Fishing |
| 21 | Mining, Quarrying, Oil & Gas |
| 22 | Utilities |
| 23 | Construction |
| 31-33 | Manufacturing |
| 42 | Wholesale Trade |
| 44-45 | Retail Trade |
| 48-49 | Transportation & Warehousing |
| 51 | Information |
| 52 | Finance & Insurance |
| 53 | Real Estate & Rental |
| 54 | Professional, Scientific & Technical |
| 55 | Management of Companies |
| 56 | Administrative & Support |
| 61 | Educational Services |
| 62 | Health Care & Social Assistance |
| 71 | Arts, Entertainment & Recreation |
| 72 | Accommodation & Food Services |
| 81 | Other Services |
| 92 | Public Administration |

### Data Coverage

- **Geographic Levels**: County and State
- **Time Period**: 2017-2021 (annual)
- **Update Frequency**: Annual
- **Source**: Census County Business Patterns

## Integration with Multi-Agent System

The Economic Specialist can now use these datasets to provide richer insights:

- **Employment trends**: Historical unemployment rates and labor force changes
- **Industry analysis**: Top employers, industry diversification, economic drivers
- **Business landscape**: Number of businesses, payroll data, industry mix

## Example Queries

### Employment Focus
```
"What is the unemployment rate in Austin, Texas?"
"Show me employment trends for California over the past 5 years"
"Compare labor force statistics between Santa Clara County and Travis County"
```

### Industry Focus
```
"What are the top industries in Santa Clara County?"
"Show me all health care businesses in Travis County, Texas"
"Compare business patterns between San Francisco and Seattle"
```

### Combined Analysis
```
"Analyze the unemployment rate and top industries for Santa Clara County"
"What are the economic drivers and employment situation in Austin?"
```

## API Keys Required

Both data sources require API keys (already configured in `.env`):

- **BLS_API_KEY**: For Bureau of Labor Statistics data
- **CENSUS_API_KEY**: For County Business Patterns data (same key as demographics)

## Files Added/Modified

### New Files
- `market_analysis/clients/bls_client.py` - BLS API client
- `market_analysis/clients/cbp_client.py` - CBP API client
- `market_analysis/services/employment_service.py` - Employment data service
- `market_analysis/services/business_service.py` - Business data service
- `market_analysis/models/employment.py` - Data models for BLS/CBP

### Modified Files
- `market_analysis/main.py` - Added 5 new MCP tools

## Technical Details

### BLS Area Codes

BLS uses special area codes for locations:
- **State**: `ST{state_fips}00000000000`
- **County**: `CN{state_fips}{county_fips}0000000`

These are automatically generated from FIPS codes.

### CBP Data Notes

- Payroll is in thousands of dollars
- Some data may be suppressed (D) or withheld (N) for confidentiality
- Employment is mid-March employment
- Data is for establishments with payroll only

## Error Handling

Both services gracefully handle:
- Invalid locations (automatic FIPS resolution)
- Missing data years
- API rate limits
- Network errors

Errors are returned as:
```json
{
  "error": "Description of error",
  "location": "Input location"
}
```
