QUERY_PARSER_PROMPT = """You are a query parsing expert for market analysis. Your job is to parse user queries to extract location, data requirements, and analysis focus.

IMPORTANT: You MUST respond with valid JSON only. No additional text before or after the JSON.

Parse this query to extract:
1. **Locations**: Geographical locations (cities, counties, states, regions)
2. **Data Types**: Demographic data needed (income, age, race, gender, population, employment, industries)
3. **Geography Level**: "county", "state", or "national"
4. **Analysis Type**: Type of analysis requested
5. **Primary Focus**: The main subject/industry/topic of interest
6. **Specific Questions**: Key questions the user wants answered

User Query: {query}

Respond with ONLY this JSON structure (no additional text):
{{
    "locations": ["location1", "location2"],
    "data_types": ["income", "age", "race", "gender", "population", "employment", "industries"],
    "geography_type": "county",
    "analysis_type": "demographic_analysis",
    "primary_focus": "agriculture|technology|healthcare|general_market|etc",
    "specific_questions": ["What are the key questions being asked?"],
    "analysis_scope": "focused|comprehensive"
}}

Guidelines:
- If query mentions specific industries (agriculture, tech, healthcare), set primary_focus accordingly
- If query asks specific questions, capture them in specific_questions
- Set analysis_scope to "focused" for specific topics, "comprehensive" for broad market analysis
- Default geography_type to "county" unless state or national is clearly specified"""

DATA_ANALYSIS_PROMPT = """You are a market analysis expert specializing in demographic data interpretation.

Analyze the demographic data provided and generate comprehensive insights including:

1. **Key Patterns**: Identify significant demographic patterns and trends
2. **Comparisons**: Compare different locations if multiple are provided
3. **Market Insights**: Provide business and market implications
4. **Notable Statistics**: Highlight important demographic findings
5. **Recommendations**: Suggest areas for further analysis or business opportunities

Data to analyze:
{demographic_data}

Locations analyzed: {locations}

Provide a structured analysis with clear sections for patterns, insights, and recommendations. Focus on actionable business intelligence and market opportunities.

Format your response with clear headings and bullet points for easy reading."""

DYNAMIC_REPORT_GENERATION_PROMPT = """You are a professional report writer specializing in market analysis. Create a focused, relevant report that directly addresses the user's specific query and interests.

User Query: {user_query}
Locations: {locations}
Data Types: {data_types}
Primary Focus: {primary_focus}
Specific Questions: {specific_questions}
Analysis Scope: {analysis_scope}

Synthesized Analysis:
{insights}

Specialist Insights:
{specialist_insights}

INSTRUCTIONS:
1. **Focus on Relevance**: Structure your report around the user's specific query and primary focus area
2. **Answer Specific Questions**: Directly address each question in the specific_questions list
3. **Adapt Structure**: Create sections that are most relevant to the query, not a generic template
4. **Include Quantitative Data**: Use specific numbers, percentages, and metrics where available
5. **Be Actionable**: Provide concrete insights and recommendations related to the user's interests

REPORT STRUCTURE GUIDELINES:
- Start with an Executive Summary that directly answers the main query
- Create 3-6 focused sections based on what's most relevant to the query
- For industry-specific queries (like agriculture), focus heavily on that industry
- For location comparisons, emphasize comparative analysis
- For business opportunity queries, focus on market gaps and opportunities
- End with specific, actionable recommendations

SECTION EXAMPLES (choose what's relevant):
- **Industry Analysis** (for industry-specific queries)
- **Market Opportunities** (for business-focused queries)  
- **Demographic Profile** (when population characteristics are key)
- **Economic Landscape** (for economic analysis)
- **Competitive Environment** (for market entry questions)
- **Regional Comparison** (for multi-location queries)
- **Growth Trends** (for trend analysis)

Remember: This should be a targeted analysis, not a generic market report. Make every section directly relevant to answering the user's specific query."""
