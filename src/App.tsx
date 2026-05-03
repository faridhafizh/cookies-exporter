import React, { useState, useEffect, useMemo } from 'react';
import { 
  ShieldCheck, 
  Search, 
  Download, 
  RefreshCw, 
  Monitor as BrowserIcon,
  LayoutGrid,
  ShieldAlert,
  CheckCircle2,
  Filter,
  FileJson,
  FileText,
  Copy
} from 'lucide-react';

interface Browser {
  name: string;
  path: string;
  type: string;
}

interface Cookie {
  name: string;
  value: string;
  domain: string;
  path: string;
  expires: number | null;
  secure: boolean;
  http_only: boolean;
  browser: string;
}

// Declare the electron API globally
declare global {
  interface Window {
    electronAPI: {
      extractCookies: (args: { browser?: string; domain?: string }) => Promise<any>;
      detectBrowsers: () => Promise<Browser[]>;
    };
  }
}

const App = () => {
  const [browsers, setBrowsers] = useState<Browser[]>([]);
  const [cookies, setCookies] = useState<Cookie[]>([]);
  const [loading, setLoading] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [filter, setFilter] = useState('');
  const [selectedBrowser, setSelectedBrowser] = useState<string | null>(null);

  useEffect(() => {
    detectBrowsers();
  }, []);

  const detectBrowsers = async () => {
    setLoading(true);
    try {
      const detected = await window.electronAPI.detectBrowsers();
      setBrowsers(detected || []);
    } catch (err) {
      console.error("Failed to detect browsers:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleScan = async () => {
    setScanning(true);
    try {
      const results = await window.electronAPI.extractCookies({ 
        browser: selectedBrowser || undefined,
        domain: filter || undefined
      });
      
      // The results come as an array of messages, the first one should be our JSON
      if (results && results[0]) {
        try {
          const parsedCookies = typeof results[0] === 'string' ? JSON.parse(results[0]) : results[0];
          setCookies(parsedCookies);
        } catch (e) {
             console.error("Error parsing cookies:", e);
        }
      }
    } catch (err) {
      console.error("Extraction failed:", err);
    } finally {
      setScanning(false);
    }
  };

  // ⚡ Bolt Optimization: Memoize the filtered cookies and lift toLowerCase() out of the loop
  // What: Uses useMemo to prevent recalculating filtered cookies on unrelated renders, and computes filter.toLowerCase() once.
  // Why: Avoids unnecessary O(n) array filter operations and repeated string allocations.
  // Impact: Reduces CPU cycles during typing and prevents re-filtering when unrelated state changes.
  const filteredCookies = useMemo(() => {
    if (!filter) return cookies;
    const lowerFilter = filter.toLowerCase();
    return cookies.filter(c =>
      c.domain.toLowerCase().includes(lowerFilter) ||
      c.name.toLowerCase().includes(lowerFilter)
    );
  }, [cookies, filter]);

  return (
    <div className="min-h-screen bg-background p-8">
      {/* Header */}
      <header className="max-w-6xl mx-auto mb-10 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="bg-primary p-2.5 rounded-xl shadow-lg shadow-indigo-200">
            <ShieldCheck className="text-white w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Cookie Exporter</h1>
            <p className="text-slate-500 text-sm font-medium">Professional Browser Forensics</p>
          </div>
        </div>
        
        <button 
          onClick={detectBrowsers}
          className="flex items-center gap-2 text-slate-500 hover:text-primary font-medium transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh Detection
        </button>
      </header>

      <main className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Sidebar: Browser Selection */}
        <section className="lg:col-span-1 space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <Filter className="w-5 h-5 text-indigo-500" />
              Target Selection
            </h2>
            
            <div className="space-y-2">
              <div 
                onClick={() => setSelectedBrowser(null)}
                className={`p-3 rounded-lg border-2 cursor-pointer transition-all ${
                  selectedBrowser === null 
                    ? 'border-indigo-500 bg-indigo-50/50' 
                    : 'border-slate-100 hover:border-slate-200'
                }`}
              >
                <div className="flex items-center gap-3">
                  <div className="bg-slate-100 p-2 rounded-lg">
                    <CheckCircle2 className={`w-5 h-5 ${selectedBrowser === null ? 'text-indigo-600' : 'text-slate-400'}`} />
                  </div>
                  <div>
                    <p className="font-semibold text-sm">All Browsers</p>
                    <p className="text-xs text-slate-500">Scan everything detected</p>
                  </div>
                </div>
              </div>

              {browsers.map((b) => (
                <div 
                  key={b.name}
                  onClick={() => setSelectedBrowser(b.name)}
                  className={`p-3 rounded-lg border-2 cursor-pointer transition-all ${
                    selectedBrowser === b.name 
                      ? 'border-indigo-500 bg-indigo-50/50' 
                      : 'border-slate-100 hover:border-slate-200'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <div className="bg-white p-2 rounded-lg shadow-sm border border-slate-100">
                      <LayoutGrid className="w-5 h-5 text-slate-600" />
                    </div>
                    <div>
                      <p className="font-semibold text-sm">{b.name}</p>
                      <p className="text-xs text-slate-500 truncate max-w-[150px]">{b.path}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-6">
              <label className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-2 block">Domain Filter</label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input 
                  type="text" 
                  placeholder="e.g. google.com"
                  className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 transition-all font-medium"
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                />
              </div>
            </div>

            <button 
              onClick={handleScan}
              disabled={scanning}
              className="w-full mt-6 btn-primary flex items-center justify-center gap-2 py-3"
            >
              <RefreshCw className={`w-5 h-5 ${scanning ? 'animate-spin' : ''}`} />
              {scanning ? 'Extracting...' : 'Start Extraction'}
            </button>
          </div>

          <div className="bg-indigo-600 rounded-xl p-6 text-white shadow-lg shadow-indigo-200">
             <div className="flex items-start gap-4">
               <div className="bg-white/20 p-2 rounded-lg">
                 <ShieldAlert className="w-6 h-6 text-white" />
               </div>
               <div>
                 <h3 className="font-bold mb-1">Security Note</h3>
                 <p className="text-indigo-100 text-xs leading-relaxed">
                   Some modern cookies are protected by App-Bound Encryption and may be skipped. Close browsers before scanning for best results.
                 </p>
               </div>
             </div>
          </div>
        </section>

        {/* Main Content: Results Table */}
        <section className="lg:col-span-2 space-y-6">
          <div className="card h-full min-h-[500px] flex flex-col">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <Download className="w-5 h-5 text-indigo-500" />
                Extracted Cookies
                {cookies.length > 0 && (
                  <span className="bg-indigo-100 text-indigo-700 text-xs px-2 py-0.5 rounded-full font-bold ml-2">
                    {filteredCookies.length} found
                  </span>
                )}
              </h2>

              {cookies.length > 0 && (
                <div className="flex gap-2">
                  <button className="flex items-center gap-2 h-9 px-3 text-xs font-bold text-slate-600 hover:text-primary transition-colors hover:bg-slate-50 rounded-lg">
                    <FileJson className="w-4 h-4" /> JSON
                  </button>
                  <button className="flex items-center gap-2 h-9 px-3 text-xs font-bold text-slate-600 hover:text-primary transition-colors hover:bg-slate-50 rounded-lg">
                    <FileText className="w-4 h-4" /> Netscape
                  </button>
                </div>
              )}
            </div>

            <div className="flex-1 overflow-auto border border-slate-100 rounded-lg bg-slate-50/30">
              {cookies.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-slate-400 p-10 text-center">
                  <div className="bg-white p-4 rounded-full shadow-sm mb-4">
                    <Search className="w-10 h-10 text-slate-200" />
                  </div>
                  <p className="font-medium text-slate-500">No cookies extracted yet</p>
                  <p className="text-sm">Configure your filters and click "Start Extraction"</p>
                </div>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead className="bg-white border-b border-slate-100 sticky top-0">
                    <tr>
                      <th className="px-4 py-3 font-bold text-slate-400 uppercase text-[10px] tracking-wider">Browser</th>
                      <th className="px-4 py-3 font-bold text-slate-400 uppercase text-[10px] tracking-wider">Domain</th>
                      <th className="px-4 py-3 font-bold text-slate-400 uppercase text-[10px] tracking-wider">Name</th>
                      <th className="px-4 py-3 font-bold text-slate-400 uppercase text-[10px] tracking-wider">Value</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredCookies.map((cookie, i) => (
                      <tr key={i} className="hover:bg-indigo-50/30 transition-colors group">
                        <td className="px-4 py-3 font-medium text-xs text-slate-500">{cookie.browser}</td>
                        <td className="px-4 py-3 font-bold text-slate-700">{cookie.domain}</td>
                        <td className="px-4 py-3 font-medium text-slate-600">{cookie.name}</td>
                        <td className="px-4 py-3">
                          <code className="text-xs bg-white border border-slate-200 px-1.5 py-0.5 rounded text-indigo-600 truncate max-w-[150px] block font-mono">
                            {cookie.value}
                          </code>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </section>
      </main>
      
      <footer className="max-w-6xl mx-auto mt-10 border-t border-slate-200 pt-6 text-center text-slate-400 text-xs font-medium">
        &copy; 2026 Cookie Exporter Professional &bull; Secure Local Processing &bull; Version 1.0.0
      </footer>
    </div>
  );
};

export default App;
