"use client";

import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { ShieldAlert, Layers, Activity, Loader2 } from 'lucide-react';

// Hardcoding the available funds for the UI to match your backend scraper tests
const availableFunds = [
  "HDFC Top 100",
  "Mirae Asset Large Cap",
  "Parag Parikh Flexi Cap",
  "Axis Bluechip",
  "ICICI Pru Bluechip",
  "Nippon India Large Cap"
];

export default function Dashboard() {
  const [selectedFunds, setSelectedFunds] = useState<string[]>(["HDFC Top 100", "Mirae Asset Large Cap"]);
  const [results, setResults] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasAnalyzed, setHasAnalyzed] = useState(false);

  const toggleFund = (fund: string) => {
    setSelectedFunds(prev => 
      prev.includes(fund) ? prev.filter(f => f !== fund) : [...prev, fund]
    );
  };

  // ── THIS IS WHERE NEXT.JS TALKS TO FASTAPI ──
  const runAnalysis = async () => {
    if (selectedFunds.length < 2) return;
    setIsLoading(true);
    
    try {
      const response = await fetch("http://127.0.0.1:8000/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ funds: selectedFunds })
      });
      
      if (!response.ok) throw new Error("Backend not responding");
      
      const data = await response.json();
      if (data.status === "success") {
        setResults(data.analysis);
        setHasAnalyzed(true);
      }
    } catch (error) {
      console.error("API Error:", error);
      alert("Failed to connect to FastAPI. Is your Python server running?");
    } finally {
      setIsLoading(false);
    }
  };

  // Format the API data for our charts
  const chartData = results.map(r => ({
    name: `${r.fund_a.split(' ')[0]} & ${r.fund_b.split(' ')[0]}`,
    overlap: r.weighted_overlap_percentage,
    // Turn the bar red if overlap is dangerously high (> 50%)
    color: r.weighted_overlap_percentage > 50 ? '#EF4444' : '#3B82F6'
  }));

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col md:flex-row font-sans">
      
      {/* SIDEBAR */}
      <div className="w-full md:w-80 bg-white border-r border-slate-200 p-6 flex flex-col h-screen sticky top-0">
        <h2 className="text-xl font-bold text-slate-800 mb-2">Portfolio Builder</h2>
        <p className="text-sm text-slate-500 mb-6">Select funds to analyze overlap.</p>
        
        <div className="space-y-2 overflow-y-auto mb-6">
          {availableFunds.map(fund => (
            <button
              key={fund}
              onClick={() => toggleFund(fund)}
              className={`w-full text-left px-4 py-3 rounded-xl border transition-all ${
                selectedFunds.includes(fund) 
                  ? 'bg-blue-50 border-blue-200 text-blue-700' 
                  : 'bg-white border-slate-200 text-slate-600 hover:border-slate-300'
              }`}
            >
              <span className="text-sm font-medium">{fund}</span>
            </button>
          ))}
        </div>

        <button 
          onClick={runAnalysis}
          disabled={selectedFunds.length < 2 || isLoading}
          className="mt-auto w-full bg-slate-900 text-white font-semibold py-3 px-4 rounded-xl hover:bg-slate-800 transition-colors disabled:bg-slate-300 flex justify-center items-center"
        >
          {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Run Deep Analysis"}
        </button>
      </div>

      {/* MAIN DASHBOARD */}
      <div className="flex-1 p-8 md:p-12 overflow-y-auto">
        <div className="max-w-5xl mx-auto">
          
          <header className="mb-10">
            <h1 className="text-4xl font-extrabold text-slate-900 tracking-tight">Mutual Fund X-Ray</h1>
            <p className="text-lg text-slate-500 mt-2">Exposing the illusion of diversification using real-time API data.</p>
          </header>

          {hasAnalyzed ? (
            <>
              {/* METRIC CARDS */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
                <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start space-x-4">
                  <div className="p-3 bg-slate-100 rounded-lg"><Layers className="w-6 h-6 text-slate-600" /></div>
                  <div>
                    <p className="text-sm font-medium text-slate-500">Funds Analyzed</p>
                    <p className="text-3xl font-bold text-slate-900">{selectedFunds.length}</p>
                  </div>
                </div>
                
                <div className="bg-white p-6 rounded-2xl border border-red-100 shadow-sm flex items-start space-x-4">
                  <div className="p-3 bg-red-50 rounded-lg"><ShieldAlert className="w-6 h-6 text-red-600" /></div>
                  <div>
                    <p className="text-sm font-medium text-red-500">Max Duplication Detected</p>
                    <p className="text-3xl font-bold text-red-600">
                      {Math.max(...results.map(r => r.weighted_overlap_percentage))}%
                    </p>
                  </div>
                </div>
              </div>

              {/* CHARTS AREA */}
              <div className="bg-white p-8 rounded-2xl border border-slate-200 shadow-sm">
                <h3 className="text-xl font-bold text-slate-800 mb-6">Pairwise Weighted Overlap</h3>
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                      <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#64748b', fontSize: 12}} />
                      <YAxis tickFormatter={(value) => `${value}%`} axisLine={false} tickLine={false} tick={{fill: '#64748b'}} />
                      <Tooltip 
                        cursor={{fill: 'transparent'}}
                        contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                        formatter={(value) => [`${value}%`, 'Overlap']}
                      />
                      <Bar dataKey="overlap" radius={[8, 8, 0, 0]} barSize={60}>
                        {chartData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 bg-white rounded-2xl border border-slate-200 border-dashed">
              <Activity className="w-12 h-12 text-slate-300 mb-4" />
              <p className="text-slate-500 font-medium">Select funds from the sidebar and run the analysis.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}