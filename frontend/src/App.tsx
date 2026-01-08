import { useState, useEffect } from 'react';
import { getPapers, triggerPipeline, getSettings, updateSetting } from './lib/api';
import type { Paper, Setting } from './lib/api';
import { Sparkles, FileText, Settings as SettingsIcon, RefreshCw, ExternalLink, Save } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import clsx from 'clsx';
import { format } from 'date-fns';

type View = 'dashboard' | 'settings';

function App() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null);
  const [currentView, setCurrentView] = useState<View>('dashboard');

  const fetchPapers = async () => {
    setLoading(true);
    try {
      const data = await getPapers(true);
      setPapers(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (currentView === 'dashboard') {
      fetchPapers();
    }
  }, [currentView]);

  const handleRefresh = async () => {
    setRefreshing(true);
    await triggerPipeline();
    setTimeout(() => {
      fetchPapers();
      setRefreshing(false);
    }, 5000);
  };

  return (
    <div className="min-h-screen bg-background text-foreground font-sans flex">
      {/* Sidebar */}
      <aside className="w-64 border-r border-border p-6 flex flex-col gap-6 fixed h-full bg-card/30 backdrop-blur-xl">
        <div className="flex items-center gap-2 text-primary font-bold text-xl">
          <Sparkles className="w-6 h-6" />
          <span>Paper Agent</span>
        </div>

        <nav className="flex flex-col gap-2">
          <button
            onClick={() => { setSelectedPaper(null); setCurrentView('dashboard'); }}
            className={clsx("flex items-center gap-3 px-4 py-3 rounded-xl transition-all",
              currentView === 'dashboard' && !selectedPaper ? "bg-primary/10 text-primary" : "hover:bg-white/5 text-muted-foreground")}
          >
            <FileText className="w-5 h-5" />
            Feed
          </button>
          <button
            onClick={() => { setSelectedPaper(null); setCurrentView('settings'); }}
            className={clsx("flex items-center gap-3 px-4 py-3 rounded-xl transition-all",
              currentView === 'settings' ? "bg-primary/10 text-primary" : "hover:bg-white/5 text-muted-foreground")}
          >
            <SettingsIcon className="w-5 h-5" />
            Settings
          </button>
        </nav>

        <div className="mt-auto">
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="w-full flex items-center justify-center gap-2 bg-secondary hover:bg-secondary/80 text-secondary-foreground px-4 py-3 rounded-xl font-medium transition-all"
          >
            <RefreshCw className={clsx("w-5 h-5", refreshing && "animate-spin")} />
            {refreshing ? "Updating..." : "Run Pipeline"}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="ml-64 flex-1 p-8">
        <AnimatePresence mode='wait'>
          {currentView === 'settings' ? (
            <SettingsView key="settings" />
          ) : selectedPaper ? (
            <PaperDetail paper={selectedPaper} onBack={() => setSelectedPaper(null)} key="detail" />
          ) : (
            <Dashboard papers={papers} loading={loading} onSelect={setSelectedPaper} key="dashboard" />
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}

const Dashboard = ({ papers, loading, onSelect }: { papers: Paper[], loading: boolean, onSelect: (p: Paper) => void }) => {
  if (loading) return <div className="flex items-center justify-center h-full text-muted-foreground">Loading papers...</div>;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-6"
    >
      <header>
        <h1 className="text-3xl font-bold tracking-tight">Daily Briefing</h1>
        <p className="text-muted-foreground mt-2">Top efficiency & on-device AI papers.</p>
      </header>

      <div className="grid gap-6">
        {papers.map((paper, i) => (
          <motion.div
            key={paper.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            onClick={() => onSelect(paper)}
            className="group relative bg-card/50 hover:bg-card border border-white/5 hover:border-primary/20 rounded-2xl p-6 transition-all cursor-pointer overflow-hidden backdrop-blur-sm"
          >
            <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-primary/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

            <div className="flex justify-between items-start gap-4">
              <div>
                <h3 className="text-xl font-semibold group-hover:text-primary transition-colors">{paper.title}</h3>
                <p className="text-sm text-muted-foreground mt-1">{paper.authors} • {format(new Date(paper.published_date), 'MMM d, yyyy')}</p>
              </div>
              <div className="flex items-center gap-2">
                <span className={clsx("px-3 py-1 rounded-full text-xs font-bold font-mono",
                  paper.relevance_score > 80 ? "bg-green-500/10 text-green-400" : "bg-yellow-500/10 text-yellow-400"
                )}>
                  {paper.relevance_score}
                </span>
              </div>
            </div>

            <p className="mt-4 text-muted-foreground line-clamp-2">{paper.summary}</p>

            {paper.is_deep_researched && (
              <div className="mt-4 flex items-center gap-2 text-xs font-medium text-purple-400">
                <Sparkles className="w-3 h-3" />
                Deep Research Available
              </div>
            )}
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};

const PaperDetail = ({ paper, onBack }: { paper: Paper, onBack: () => void }) => {
  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -20 }}
      className="max-w-4xl mx-auto space-y-8"
    >
      <button onClick={onBack} className="text-muted-foreground hover:text-primary transition-colors text-sm font-medium">
        ← Back to feed
      </button>

      <div className="space-y-4">
        <h1 className="text-4xl font-bold leading-tight">{paper.title}</h1>
        <div className="flex items-center gap-4 text-muted-foreground">
          <span>{paper.authors}</span>
          <span>•</span>
          <a href={paper.url} target="_blank" rel="noreferrer" className="flex items-center gap-1 hover:text-primary transition-colors">
            ArXiv <ExternalLink className="w-4 h-4" />
          </a>
        </div>
      </div>

      <div className="p-6 rounded-2xl bg-card/50 border border-white/5">
        <h3 className="text-lg font-semibold mb-2">Abstract</h3>
        <p className="text-muted-foreground leading-relaxed">{paper.summary}</p>
      </div>

      {paper.deep_research_content && (
        <div className="space-y-6">
          <div className="flex items-center gap-2 text-purple-400 font-bold text-xl border-b border-white/5 pb-4">
            <Sparkles className="w-6 h-6" />
            Deep Analysis
          </div>
          <div className="prose prose-invert max-w-none prose-p:text-gray-300 prose-headings:text-white prose-strong:text-white">
            <pre className="whitespace-pre-wrap font-sans">{paper.deep_research_content}</pre>
          </div>
        </div>
      )}
    </motion.div>
  );
};

const SettingsView = () => {
  const [settings, setSettings] = useState<Setting[]>([]);

  useEffect(() => {
    getSettings().then(setSettings);
  }, []);

  const handleSave = async (key: string, value: string) => {
    await updateSetting(key, value);
    // Optimistic update
    setSettings(prev => prev.map(s => s.key === key ? { ...s, value } : s));
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-8 max-w-2xl"
    >
      <header>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground mt-2">Configure prompts and system behavior.</p>
      </header>

      <div className="space-y-6">
        {/* Note: In a real app we would have defined keys. Here we just show what's in DB or allow adding new ones if we built that UI.
                    For now, since DB settings table might be empty initially, we should show a message.
                    Also prompts logic in backend currently uses hardcoded strings in prompts.py.
                    To fully satisfy "configurable prompts via Web", we need to update `processor.py` to read from DB settings or fall back to defaults.
                */}

        <div className="bg-card/50 rounded-2xl p-6 border border-white/5">
          <h3 className="text-lg font-semibold mb-4">System configuration</h3>
          <p className="text-muted-foreground text-sm mb-4">
            Override system prompts or API configuration keys here.
          </p>

          {settings.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              No custom settings found. System is using defaults.
            </div>
          ) : (
            <div className="space-y-4">
              {settings.map(setting => (
                <div key={setting.key} className="space-y-2">
                  <label className="text-sm font-medium">{setting.key}</label>
                  <div className="flex gap-2">
                    <input
                      className="flex-1 bg-background border border-input rounded-md px-3 py-2 text-sm"
                      defaultValue={setting.value}
                      onBlur={(e) => handleSave(setting.key, e.target.value)}
                    />
                    <button className="p-2 hover:bg-white/10 rounded-md">
                      <Save className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}

export default App;
