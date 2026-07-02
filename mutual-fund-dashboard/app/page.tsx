"use client";

import React, { useState, useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { ShieldAlert, Layers, CheckCircle2 } from 'lucide-react';
import fundData from '../data/portfolio_data.json';

// Type definition for our data
type FundData = Record<string, string[]>;
const data = fundData as FundData;
const availableFunds = Object.keys(data);

export default function Dashboard() {
  const [selectedFunds, setSelectedFunds] = useState<string[]>([
    "HDFC Top 100", 
    "Mirae Asset Large Cap", 
    "Parag Parikh Flexi Cap"
  ]);

  const toggleFund = (fund: string) => {
    setSelectedFunds(prev => 
      prev.includes(fund) ? prev.filter(f => f !== fund) : [...prev, fund]
    );
  };

  // Calculate overlap metrics
  const metrics = useMemo(() => {
    let assumed = 0;
    const uniqueStocks = new Set<string>();
    
    selectedFunds.forEach(fund => {
      assumed += data[fund].length;
      data[fund].forEach(stock => uniqueStocks.add(stock));
    });

    const uniqueCount = uniqueStocks.size;
    return {
      assumed,
      unique: uniqueCount,
      duplicated: assumed - uniqueCount
    };
  }, [selectedFunds]);

  const chartData = [
    { name: 'Real Diversification', value: metrics.unique, color: '#10B981' },
    { name: 'Wasted Overlap', value: metrics.duplicated, color: '#EF4444' }
  ];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col md:flex-row font-sans">
      
      {/* SIDEBAR */}
      <div className="w-full md:w-80 bg-white border-r border-slate-200 p-6 flex flex-col h-screen sticky top-0">
        <h2 className="text-xl font-bold text-slate-800 mb-2">Portfolio Builder</h2>
        <p className="text-sm text-slate-500 mb-6">Select funds to analyze overlap.</p>
        
        <div className="space-y-2 overflow-y-auto">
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
      </div>

      {/* MAIN DASHBOARD */}
      <div className="flex-1 p-8 md:p-12">
        <div className="max-w-5xl mx-auto">
          
          <header className="mb-10">
            <h1 className="text-4xl font-extrabold text-slate-900 tracking-tight">Mutual Fund X-Ray</h1>
            <p className="text-lg text-slate-500 mt-2">Exposing the illusion of diversification.</p>
          </header>

          {/* METRIC CARDS */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start space-x-4">
              <div className="p-3 bg-slate-100 rounded-lg"><Layers className="w-6 h-6 text-slate-600" /></div>
              <div>
                <p className="text-sm font-medium text-slate-500">Funds Selected</p>
                <p className="text-3xl font-bold text-slate-900">{selectedFunds.length}</p>
              </div>
            </div>
            
            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start space-x-4">
              <div className="p-3 bg-blue-50 rounded-lg"><CheckCircle2 className="w-6 h-6 text-blue-600" /></div>
              <div>
                <p className="text-sm font-medium text-slate-500">Actual Unique Stocks</p>
                <p className="text-3xl font-bold text-slate-900">{metrics.unique}</p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-2xl border border-red-100 shadow-sm flex items-start space-x-4">
              <div className="p-3 bg-red-50 rounded-lg"><ShieldAlert className="w-6 h-6 text-red-600" /></div>
              <div>
                <p className="text-sm font-medium text-red-500">Duplications Found</p>
                <p className="text-3xl font-bold text-red-600">{metrics.duplicated}</p>
              </div>
            </div>
          </div>

          {/* CHARTS AREA */}
          <div className="bg-white p-8 rounded-2xl border border-slate-200 shadow-sm">
            <h3 className="text-xl font-bold text-slate-800 mb-6">Diversification Impact</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                  <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#64748b', fontSize: 14}} />
                  <Tooltip 
                    cursor={{fill: 'transparent'}}
                    contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                  />
                  <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={80}>
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}