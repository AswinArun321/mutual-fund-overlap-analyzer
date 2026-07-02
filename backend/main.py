import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Mutual Fund X-Ray API (v2)")

# Allow the Next.js frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

class PortfolioAnalyzer:
    def __init__(self):
        self.data_path = "data/holdings.json"
        self.data = self._load_data()

    def _load_data(self):
        """Loads the scraped database into memory."""
        if not os.path.exists(self.data_path):
            print(f"Warning: Database not found at {self.data_path}.")
            return {}
        with open(self.data_path, "r") as f:
            return json.load(f)

    def calculate_weighted_overlap(self, fund_a: str, fund_b: str) -> float:
        """Calculates overlap based on actual portfolio weightings, not just presence."""
        if fund_a not in self.data or fund_b not in self.data:
            raise ValueError(f"Data missing for selected funds.")
            
        portfolio_a = self.data[fund_a]
        portfolio_b = self.data[fund_b]
        
        all_stocks = set(portfolio_a.keys()).union(set(portfolio_b.keys()))
        
        intersection_sum = 0.0
        union_sum = 0.0
        
        for stock in all_stocks:
            weight_a = portfolio_a.get(stock, 0.0)
            weight_b = portfolio_b.get(stock, 0.0)
            
            # Weighted Intersection: The minimum weight both funds hold
            intersection_sum += min(weight_a, weight_b)
            # Weighted Union: The maximum weight either fund holds
            union_sum += max(weight_a, weight_b)
            
        if union_sum == 0:
            return 0.0
            
        return round((intersection_sum / union_sum) * 100, 2)

analyzer = PortfolioAnalyzer()

class OverlapRequest(BaseModel):
    funds: List[str]

@app.post("/api/analyze")
async def analyze_portfolio(request: OverlapRequest):
    if len(request.funds) < 2:
        raise HTTPException(status_code=400, detail="Select at least two funds.")
        
    # Refresh data on every API call so the latest scraper data is always used
    analyzer.data = analyzer._load_data() 
        
    results = []
    funds = request.funds
    
    try:
        for i in range(len(funds)):
            for j in range(i + 1, len(funds)):
                overlap_score = analyzer.calculate_weighted_overlap(funds[i], funds[j])
                results.append({
                    "fund_a": funds[i],
                    "fund_b": funds[j],
                    "weighted_overlap_percentage": overlap_score
                })
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
            
    return {"status": "success", "analysis": results}