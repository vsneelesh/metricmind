"""
LangGraph-powered Ad Performance Agent
Specialized for Meta/Google Ads CSV analysis with creative improvement suggestions
"""

import pandas as pd
import numpy as np
from typing import TypedDict, Annotated, Sequence, Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
import operator
import json
import os


# Define Agent State
class AdAnalysisState(TypedDict):
    """State for the ad performance analysis agent"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    df_info: dict
    column_descriptions: dict
    current_query: str
    analysis_type: str  # 'performance', 'creative', 'budget', 'audience'
    metrics_calculated: dict
    insights: list
    creative_suggestions: list
    visualizations: list
    platform: str  # 'meta', 'google', or 'unknown'


class LangGraphAdAgent:
    """
    Advanced ad performance agent using LangGraph for:
    - Multi-step reasoning
    - Automated tool selection
    - Creative improvement suggestions
    - Platform-specific insights
    """
    
    def __init__(self, csv_path: str, column_descriptions: dict = None):
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.column_descriptions = column_descriptions or {}
        
        # Detect platform
        self.platform = self._detect_platform()
        
        # Normalize column names for easier processing
        self.column_mapping = self._create_column_mapping()
        
        # Initialize LLM
        api_key = os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=api_key)
        
        # Create tools
        self.tools = self._create_tools()
        
        # Build graph
        self.graph = self._build_graph()
    
    def _detect_platform(self) -> str:
        """Detect if CSV is from Meta or Google Ads"""
        columns_lower = [col.lower() for col in self.df.columns]
        
        # Meta Ads indicators
        meta_keywords = ['campaign_name', 'ad_name', 'adset_name', 'reach', 'frequency', 
                         'cpm', 'link_clicks', 'post_engagement']
        
        # Google Ads indicators
        google_keywords = ['campaign', 'ad_group', 'keyword', 'quality_score', 
                          'search_impression_share', 'avg_position']
        
        meta_score = sum(1 for keyword in meta_keywords if any(keyword in col for col in columns_lower))
        google_score = sum(1 for keyword in google_keywords if any(keyword in col for col in columns_lower))
        
        if meta_score > google_score:
            return 'meta'
        elif google_score > meta_score:
            return 'google'
        return 'unknown'
    
    def _create_column_mapping(self) -> dict:
        """Create standardized column name mapping"""
        mapping = {}
        columns_lower = {col: col.lower() for col in self.df.columns}
        
        # Common metrics to look for
        patterns = {
            'campaign': ['campaign', 'campaign_name', 'campaignname'],
            'adset': ['ad_set', 'adset', 'ad_group', 'adgroup'],
            'ad_name': ['ad_name', 'adname', 'ad'],
            'impressions': ['impressions', 'impr'],
            'clicks': ['clicks', 'link_clicks'],
            'cost': ['spend', 'cost', 'amount_spent'],
            'conversions': ['conversions', 'purchases', 'results'],
            'revenue': ['revenue', 'purchase_value', 'conversion_value'],
            'ctr': ['ctr', 'click_through_rate'],
            'cpc': ['cpc', 'cost_per_click'],
            'cpm': ['cpm', 'cost_per_1000_impressions']
        }
        
        for standard_name, variations in patterns.items():
            for col, col_lower in columns_lower.items():
                if any(var in col_lower for var in variations):
                    mapping[standard_name] = col
                    break
        
        return mapping
    
    def _create_tools(self):
        """Create specialized tools for ad performance analysis"""
        
        @tool
        def get_dataset_overview() -> str:
            """Get comprehensive overview of the ad performance dataset"""
            overview = {
                "platform": self.platform,
                "total_rows": len(self.df),
                "date_range": self._get_date_range(),
                "columns": list(self.df.columns),
                "detected_metrics": list(self.column_mapping.keys()),
                "sample_data": self.df.head(2).to_dict('records')
            }
            return json.dumps(overview, indent=2, default=str)
        
        @tool
        def calculate_key_metrics() -> str:
            """Calculate key advertising metrics (CTR, CPC, ROAS, etc.)"""
            metrics = {}
            
            try:
                # CTR
                if 'clicks' in self.column_mapping and 'impressions' in self.column_mapping:
                    clicks = self.df[self.column_mapping['clicks']].sum()
                    impressions = self.df[self.column_mapping['impressions']].sum()
                    metrics['CTR'] = f"{(clicks / impressions * 100):.2f}%"
                
                # CPC
                if 'cost' in self.column_mapping and 'clicks' in self.column_mapping:
                    cost = self.df[self.column_mapping['cost']].sum()
                    clicks = self.df[self.column_mapping['clicks']].sum()
                    metrics['CPC'] = f"${(cost / clicks):.2f}"
                
                # CPM
                if 'cost' in self.column_mapping and 'impressions' in self.column_mapping:
                    cost = self.df[self.column_mapping['cost']].sum()
                    impressions = self.df[self.column_mapping['impressions']].sum()
                    metrics['CPM'] = f"${(cost / impressions * 1000):.2f}"
                
                # ROAS
                if 'revenue' in self.column_mapping and 'cost' in self.column_mapping:
                    revenue = self.df[self.column_mapping['revenue']].sum()
                    cost = self.df[self.column_mapping['cost']].sum()
                    metrics['ROAS'] = f"{(revenue / cost):.2f}x"
                
                # Conversion Rate
                if 'conversions' in self.column_mapping and 'clicks' in self.column_mapping:
                    conversions = self.df[self.column_mapping['conversions']].sum()
                    clicks = self.df[self.column_mapping['clicks']].sum()
                    metrics['Conversion_Rate'] = f"{(conversions / clicks * 100):.2f}%"
                
                # Total Spend
                if 'cost' in self.column_mapping:
                    metrics['Total_Spend'] = f"${self.df[self.column_mapping['cost']].sum():.2f}"
                
                # Total Conversions
                if 'conversions' in self.column_mapping:
                    metrics['Total_Conversions'] = int(self.df[self.column_mapping['conversions']].sum())
                
            except Exception as e:
                return f"Error calculating metrics: {str(e)}"
            
            return json.dumps(metrics, indent=2)
        
        @tool
        def get_top_performers(metric: str, top_n: int = 5) -> str:
            """Get top performing campaigns, ad sets, or ads by a specific metric.
            metric: 'ctr', 'conversions', 'roas', 'clicks', 'impressions'
            """
            try:
                # Find grouping column
                group_col = None
                if 'campaign' in self.column_mapping:
                    group_col = self.column_mapping['campaign']
                elif 'ad_name' in self.column_mapping:
                    group_col = self.column_mapping['ad_name']
                
                if not group_col:
                    return "No campaign or ad name column found"
                
                # Calculate metric
                if metric.lower() == 'ctr' and 'clicks' in self.column_mapping and 'impressions' in self.column_mapping:
                    result = self.df.groupby(group_col).agg({
                        self.column_mapping['clicks']: 'sum',
                        self.column_mapping['impressions']: 'sum'
                    })
                    result['CTR'] = (result[self.column_mapping['clicks']] / result[self.column_mapping['impressions']] * 100)
                    top = result.nlargest(top_n, 'CTR')[['CTR']]
                    return top.to_json(orient='index')
                
                elif metric.lower() in self.column_mapping:
                    col = self.column_mapping[metric.lower()]
                    result = self.df.groupby(group_col)[col].sum().nlargest(top_n)
                    return result.to_json(orient='index')
                
                return f"Metric '{metric}' not found or cannot be calculated"
                
            except Exception as e:
                return f"Error: {str(e)}"
        
        @tool
        def get_worst_performers(metric: str, bottom_n: int = 5) -> str:
            """Get worst performing campaigns, ad sets, or ads by a specific metric.
            metric: 'ctr', 'conversions', 'roas', 'clicks'
            """
            try:
                group_col = None
                if 'campaign' in self.column_mapping:
                    group_col = self.column_mapping['campaign']
                elif 'ad_name' in self.column_mapping:
                    group_col = self.column_mapping['ad_name']
                
                if not group_col:
                    return "No campaign or ad name column found"
                
                if metric.lower() == 'ctr' and 'clicks' in self.column_mapping and 'impressions' in self.column_mapping:
                    result = self.df.groupby(group_col).agg({
                        self.column_mapping['clicks']: 'sum',
                        self.column_mapping['impressions']: 'sum'
                    })
                    result['CTR'] = (result[self.column_mapping['clicks']] / result[self.column_mapping['impressions']] * 100)
                    worst = result.nsmallest(bottom_n, 'CTR')[['CTR']]
                    return worst.to_json(orient='index')
                
                elif metric.lower() in self.column_mapping:
                    col = self.column_mapping[metric.lower()]
                    result = self.df.groupby(group_col)[col].sum().nsmallest(bottom_n)
                    return result.to_json(orient='index')
                
                return f"Metric '{metric}' not found"
                
            except Exception as e:
                return f"Error: {str(e)}"
        
        @tool
        def detect_performance_anomalies(threshold: float = 2.0) -> str:
            """Detect anomalies in ad performance using statistical analysis.
            Returns campaigns/ads with unusual performance patterns.
            """
            anomalies = {}
            
            try:
                # Check CTR anomalies
                if 'clicks' in self.column_mapping and 'impressions' in self.column_mapping:
                    self.df['ctr'] = self.df[self.column_mapping['clicks']] / self.df[self.column_mapping['impressions']] * 100
                    mean_ctr = self.df['ctr'].mean()
                    std_ctr = self.df['ctr'].std()
                    
                    ctr_anomalies = self.df[abs(self.df['ctr'] - mean_ctr) > threshold * std_ctr]
                    
                    if len(ctr_anomalies) > 0:
                        anomalies['CTR_Anomalies'] = {
                            'count': len(ctr_anomalies),
                            'samples': ctr_anomalies.head(3).to_dict('records')
                        }
                
                # Check cost anomalies
                if 'cost' in self.column_mapping:
                    cost_col = self.column_mapping['cost']
                    mean_cost = self.df[cost_col].mean()
                    std_cost = self.df[cost_col].std()
                    
                    cost_anomalies = self.df[abs(self.df[cost_col] - mean_cost) > threshold * std_cost]
                    
                    if len(cost_anomalies) > 0:
                        anomalies['Cost_Anomalies'] = {
                            'count': len(cost_anomalies),
                            'samples': cost_anomalies.head(3).to_dict('records')
                        }
                
            except Exception as e:
                return f"Error detecting anomalies: {str(e)}"
            
            return json.dumps(anomalies, indent=2, default=str)
        
        @tool
        def analyze_budget_efficiency() -> str:
            """Analyze budget allocation efficiency across campaigns"""
            try:
                if 'cost' not in self.column_mapping or 'campaign' not in self.column_mapping:
                    return "Required columns not found"
                
                cost_col = self.column_mapping['cost']
                campaign_col = self.column_mapping['campaign']
                
                budget_analysis = self.df.groupby(campaign_col)[cost_col].sum().sort_values(ascending=False)
                
                total_spend = budget_analysis.sum()
                budget_analysis_pct = (budget_analysis / total_spend * 100).round(2)
                
                result = {
                    'total_spend': f"${total_spend:.2f}",
                    'campaign_breakdown': budget_analysis.head(10).to_dict(),
                    'budget_concentration': f"Top 3 campaigns account for {budget_analysis_pct.head(3).sum():.1f}% of spend"
                }
                
                return json.dumps(result, indent=2)
                
            except Exception as e:
                return f"Error: {str(e)}"
        
        @tool
        def get_creative_performance_insights() -> str:
            """Analyze creative performance patterns and provide improvement suggestions"""
            insights = []
            
            try:
                # Analyze CTR patterns
                if 'clicks' in self.column_mapping and 'impressions' in self.column_mapping:
                    self.df['ctr'] = self.df[self.column_mapping['clicks']] / self.df[self.column_mapping['impressions']] * 100
                    avg_ctr = self.df['ctr'].mean()
                    
                    insights.append(f"Average CTR: {avg_ctr:.2f}%")
                    
                    if avg_ctr < 1.0:
                        insights.append("⚠️ Low CTR detected - Consider improving ad copy and visuals")
                    elif avg_ctr > 3.0:
                        insights.append("✅ Strong CTR - Creative resonates well with audience")
                
                # Analyze conversion patterns
                if 'conversions' in self.column_mapping and 'clicks' in self.column_mapping:
                    conv_rate = (self.df[self.column_mapping['conversions']].sum() / 
                                self.df[self.column_mapping['clicks']].sum() * 100)
                    
                    insights.append(f"Conversion Rate: {conv_rate:.2f}%")
                    
                    if conv_rate < 2.0:
                        insights.append("⚠️ Low conversion rate - Review landing page experience")
                
                # Cost efficiency
                if 'cost' in self.column_mapping and 'conversions' in self.column_mapping:
                    cpa = self.df[self.column_mapping['cost']].sum() / self.df[self.column_mapping['conversions']].sum()
                    insights.append(f"Cost Per Acquisition: ${cpa:.2f}")
                
            except Exception as e:
                insights.append(f"Analysis error: {str(e)}")
            
            return json.dumps(insights, indent=2)
        
        return [
            get_dataset_overview,
            calculate_key_metrics,
            get_top_performers,
            get_worst_performers,
            detect_performance_anomalies,
            analyze_budget_efficiency,
            get_creative_performance_insights
        ]
    
    def _get_date_range(self) -> str:
        """Extract date range from dataset"""
        date_columns = [col for col in self.df.columns if 'date' in col.lower()]
        
        if date_columns:
            try:
                dates = pd.to_datetime(self.df[date_columns[0]])
                return f"{dates.min()} to {dates.max()}"
            except:
                pass
        
        return "Date range not available"
    
    def _build_graph(self):
        """Build the LangGraph workflow"""
        
        workflow = StateGraph(AdAnalysisState)
        
        # Create tool node
        tool_node = ToolNode(self.tools)
        
        # Define routing logic
        def should_continue(state: AdAnalysisState) -> Literal["tools", "generate_insights"]:
            """Determine next step in the workflow"""
            messages = state["messages"]
            last_message = messages[-1]
            
            # If LLM made tool calls, execute them
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
            
            # Otherwise, move to insights generation
            return "generate_insights"
        
        def call_agent(state: AdAnalysisState):
            """Call the LLM agent with tools"""
            messages = state["messages"]
            
            # Create system message with context
            system_msg = self._create_system_message()
            
            # Include all messages (tool responses are needed)
            full_messages = [system_msg] + list(messages)
            
            # Bind tools to LLM
            llm_with_tools = self.llm.bind_tools(self.tools)
            response = llm_with_tools.invoke(full_messages)
            
            return {"messages": [response]}
        
        def generate_insights(state: AdAnalysisState):
            """Generate actionable insights and creative suggestions"""
            messages = state["messages"]
            
            # Extract data from tool responses
            tool_responses = [msg.content for msg in messages if hasattr(msg, 'content') and isinstance(msg.content, str)]
            
            # Create insights prompt
            insights_prompt = f"""Based on the ad performance analysis, provide:

**Key Insights** (3-5 bullet points):
   - Most important findings from the data
   - Performance trends and patterns
   - Areas of concern or opportunity
   - Actionable recommendations

Data analyzed:
{chr(10).join(tool_responses[-3:])}

Platform: {self.platform.upper()}

Format your response as clear bullet points with actionable insights."""
            
            insights_response = self.llm.invoke([HumanMessage(content=insights_prompt)])
            
            # Parse insights only
            content = insights_response.content
            insights = []
            
            # Simple parsing - extract bullet points
            lines = content.split('\n')
            
            for line in lines:
                line = line.strip()
                if line.startswith('-') or line.startswith('•') or line.startswith('*'):
                    cleaned = line.lstrip('-•* ').strip()
                    if cleaned:
                        insights.append(cleaned)
            
            return {
                "insights": insights[:5],
                "creative_suggestions": [],  # Empty - no creative suggestions
                "messages": [insights_response]
            }
        
        # Add nodes
        workflow.add_node("agent", call_agent)
        workflow.add_node("tools", tool_node)
        workflow.add_node("generate_insights", generate_insights)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add edges
        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "tools": "tools",
                "generate_insights": "generate_insights"
            }
        )
        
        workflow.add_edge("tools", "agent")
        workflow.add_edge("generate_insights", END)
        
        return workflow.compile()
    
    def _create_system_message(self) -> SystemMessage:
        """Create system message with context"""
        column_info = "\n".join([
            f"- {col}: {desc}"
            for col, desc in self.column_descriptions.items()
        ])
        
        platform_context = {
            'meta': "Meta Ads (Facebook/Instagram)",
            'google': "Google Ads",
            'unknown': "Unknown platform"
        }
        
        content = f"""You are an expert {platform_context[self.platform]} performance analyst and creative strategist.

DATASET OVERVIEW:
- Platform: {platform_context[self.platform]}
- Total Rows: {len(self.df)}
- Columns: {len(self.df.columns)}

COLUMN DESCRIPTIONS:
{column_info}

YOUR CAPABILITIES:
1. Analyze ad performance metrics (CTR, CPC, ROAS, etc.)
2. Identify top and worst performers
3. Detect anomalies and unusual patterns
4. Provide budget optimization recommendations
5. Generate creative improvement suggestions

YOUR APPROACH:
- Use 1-3 tools to gather essential data for answering the question
- After using tools, provide a direct answer with the data you gathered
- Do NOT call more tools after receiving tool results - use the data to answer
- Provide specific numbers and examples from the tool results
- Focus on actionable insights
- Be concise and direct

IMPORTANT: Call only the most relevant tools (maximum 3), then answer the question directly with the data received.

CREATIVE IMPROVEMENT AREAS:
- Ad copy (headlines, descriptions, CTAs)
- Visual design (images, videos, colors)
- Audience targeting refinements
- A/B testing opportunities
- Landing page optimization"""
        
        return SystemMessage(content=content)
    
    def run(self, query: str) -> dict:
        """Run the agent with a query"""
        
        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "df_info": {},
            "column_descriptions": self.column_descriptions,
            "current_query": query,
            "analysis_type": self._classify_query(query),
            "metrics_calculated": {},
            "insights": [],
            "creative_suggestions": [],
            "visualizations": [],
            "platform": self.platform
        }
        
        # Run the graph with recursion limit
        try:
            result = self.graph.invoke(
                initial_state,
                config={"recursion_limit": 15}  # Increased to 15 for tool execution
            )
            
            # Extract final answer
            messages = result.get("messages", [])
            
            # Find the last AI message with content
            answer = "No response generated"
            for msg in reversed(messages):
                if isinstance(msg, AIMessage) and msg.content:
                    answer = msg.content
                    break
            
            return {
                "answer": answer,
                "insights": result.get("insights", []),
                "creative_suggestions": result.get("creative_suggestions", []),
                "charts": result.get("visualizations", []),
                "platform": self.platform
            }
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error in LangGraph execution: {error_details}")
            
            return {
                "answer": f"I encountered an error analyzing your data. Please try rephrasing your question or ask something simpler.\n\nTechnical details: {str(e)}",
                "insights": [],
                "creative_suggestions": [],
                "charts": [],
                "platform": self.platform
            }
    
    def _classify_query(self, query: str) -> str:
        """Classify the type of analysis requested"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['creative', 'copy', 'visual', 'design', 'improve']):
            return 'creative'
        elif any(word in query_lower for word in ['budget', 'spend', 'cost', 'allocation']):
            return 'budget'
        elif any(word in query_lower for word in ['audience', 'targeting', 'demographic']):
            return 'audience'
        else:
            return 'performance'
    
    def generate_descriptions(self) -> dict:
        """Generate column descriptions using LLM"""
        prompt = f"""Analyze this {self.platform.upper()} ad performance CSV and generate a brief, informative description for each column.

Platform: {self.platform.upper()}
Columns: {list(self.df.columns)}

Sample data (first 3 rows):
{self.df.head(3).to_string()}

For each column, provide:
1. What the column represents in ad performance context
2. How it's used to measure campaign success
3. Any platform-specific notes (Meta vs Google)

Return ONLY a JSON object with column names as keys and descriptions as values.
Example format:
{{
  "campaign_name": "Identifies the marketing campaign. Used to group and compare performance across different campaigns.",
  "impressions": "Number of times ads were shown. Key metric for reach and brand awareness."
}}"""

        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            print(f"Error generating descriptions: {e}")
        
        # Fallback: basic descriptions
        return {col: f"Column containing {col} data" for col in self.df.columns}
    
    def set_column_descriptions(self, descriptions: dict):
        """Update column descriptions and rebuild system context"""
        self.column_descriptions = descriptions
        # Rebuild graph with new context
        self.graph = self._build_graph()
