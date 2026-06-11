import React, { useState, useRef, useEffect } from 'react'
import { Plus, Code, ChevronDown, SlidersHorizontal, ArrowUp } from 'lucide-react'

const ChatSidebar = () => {
  const [draftMessage, setDraftMessage] = useState('')
  const [activeMenu, setActiveMenu] = useState(null)
  const [selectedAgent, setSelectedAgent] = useState('Tender Scanner')
  const [selectedModel, setSelectedModel] = useState('GPT-5.3-Codex')

  const fileInputRef = useRef(null)
  const menuRef = useRef(null)

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setActiveMenu(null)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const handleFileSelect = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = (e) => {
    const files = e.target.files
    if (files && files.length > 0) {
      console.log('Selected image file:', files[0].name)
      // File handling/preview logic can be added here
    }
    e.target.value = null // reset so the same file triggers onChange again
  }

  const handleSubmit = (event) => {
    event.preventDefault()

    if (!draftMessage.trim()) {
      return
    }

    // UI-only behavior for now; message integration comes in a later step.
    setDraftMessage('')
  }

  return (
    <aside className='h-full min-w-0'>
      <section className='relative h-full overflow-hidden rounded-md border border-zinc-800 bg-zinc-950 text-zinc-100 shadow-[0_12px_30px_rgba(0,0,0,0.35)]'>
        <div className='pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(34,211,238,0.16),transparent_58%),radial-gradient(circle_at_bottom_left,rgba(16,185,129,0.12),transparent_55%)]' />

        <div className='relative flex h-full min-h-0 flex-col p-4 sm:p-5'>
          <div className='space-y-5'>
            <span className='inline-flex w-fit items-center gap-2 rounded-full border border-zinc-700/80 bg-zinc-900/80 px-3 py-1 text-[10px] font-medium uppercase tracking-[0.24em] text-zinc-400'>
              <span className='h-2 w-2 rounded-full bg-cyan-400 shadow-[0_0_14px_rgba(34,211,238,0.9)]' />
              Welcome
            </span>

            <div className='space-y-3'>
              <p className='text-xs font-semibold uppercase tracking-[0.28em] text-zinc-500'>E-Square</p>

              <h2 className='text-[clamp(1.15rem,1.8vw,1.85rem)] font-semibold leading-tight text-zinc-100'>
                Smart AI Powered Tender Finder
              </h2>

              <p className='max-w-[30ch] text-sm leading-relaxed text-zinc-400'>
                A focused workspace to discover tenders quickly, review opportunities with confidence, and stay organized from search to shortlist.
              </p>
            </div>
          </div>

          <div className='mt-6 space-y-2'>
            <div className='rounded-md border border-zinc-800/90 bg-black/40 p-3'>
              <p className='text-[11px] uppercase tracking-[0.18em] text-zinc-500'>Workspace</p>
              <p className='mt-1 text-xs text-zinc-300'>Ready for your first AI-assisted tender search</p>
            </div>

            <div className='rounded-md border border-zinc-800/90 bg-zinc-900/70 px-3 py-2 text-xs text-zinc-400'>
              Resize this panel anytime for a wider analysis view.
            </div>
          </div>

          <form onSubmit={handleSubmit} className='mt-auto shrink-0 pt-2 pb-1'>
            <div className='flex flex-col gap-3 rounded-lg border border-[#007fd4] bg-[#0d1117] p-3 shadow-md focus-within:ring-1 focus-within:ring-[#007fd4]'>
              <textarea
                id='chat-sidebar-input'
                value={draftMessage}
                onChange={(event) => setDraftMessage(event.target.value)}
                rows={1}
                placeholder='Describe your ideal tender opportunity...'
                className='min-h-6 max-h-32 w-full resize-none bg-transparent text-[13px] leading-relaxed text-zinc-100 placeholder:text-[#525964] focus:outline-none'
                style={{ overflowY: 'hidden' }}
              />

              <div className='flex items-center justify-between font-medium text-[#8b949e]'>
                <div className='flex items-center gap-4' ref={menuRef}>
                  {/* Hidden file input for plus button */}
                  <input
                    type='file'
                    accept='image/*'
                    className='hidden'
                    ref={fileInputRef}
                    onChange={handleFileChange}
                  />

                  <button type='button' onClick={handleFileSelect} className='flex items-center justify-center hover:text-zinc-200 transition-colors' aria-label='Add context'>
                    <Plus size={15} strokeWidth={2} />
                  </button>

                  <div className='relative'>
                    <button type='button' onClick={() => setActiveMenu(activeMenu === 'agent' ? null : 'agent')} className={`flex items-center gap-1.5 transition-colors ${activeMenu === 'agent' ? 'text-zinc-200' : 'hover:text-zinc-200'}`}>
                      <Code size={15} strokeWidth={2} />
                      <span className='text-[12.5px]'>{selectedAgent}</span>
                      <ChevronDown size={12} strokeWidth={2.5} />
                    </button>
                    {activeMenu === 'agent' && (
                      <div className='absolute bottom-[130%] left-0 w-44 rounded-md border border-zinc-700 bg-[#0d1117] py-1.5 shadow-[0_4px_14px_rgba(0,0,0,0.5)] z-50'>
                        {['Tender Scanner', 'Document Analyzer', 'Code Assistant', 'Agent'].map((agent) => (
                          <button
                            key={agent}
                            type='button'
                            onClick={() => { setSelectedAgent(agent); setActiveMenu(null); }}
                            className={`block w-full px-3 py-1.5 text-left text-xs transition-colors hover:bg-zinc-800 ${selectedAgent === agent ? 'text-cyan-400 font-semibold' : 'text-zinc-300 hover:text-zinc-100'}`}
                          >
                            {agent}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className='relative'>
                    <button type='button' onClick={() => setActiveMenu(activeMenu === 'model' ? null : 'model')} className={`flex items-center gap-1.5 transition-colors ${activeMenu === 'model' ? 'text-zinc-200' : 'hover:text-zinc-200'}`}>
                      <span className='text-[12.5px]'>
                        {selectedModel} {selectedModel === 'GPT-5.3-Codex' && <span className="opacity-40 font-normal">· Xhigh</span>}
                      </span>
                      <ChevronDown size={12} strokeWidth={2.5} />
                    </button>
                    {activeMenu === 'model' && (
                      <div className='absolute bottom-[130%] left-0 w-52 rounded-md border border-zinc-700 bg-[#0d1117] py-1.5 shadow-[0_4px_14px_rgba(0,0,0,0.5)] z-50'>
                        {['GPT-5.3-Codex', 'GPT-4o', 'Claude 3.5 Sonnet'].map((model) => (
                          <button
                            key={model}
                            type='button'
                            onClick={() => { setSelectedModel(model); setActiveMenu(null); }}
                            className={`block w-full px-3 py-1.5 text-left text-xs transition-colors hover:bg-zinc-800 ${selectedModel === model ? 'text-cyan-400 font-semibold' : 'text-zinc-300 hover:text-zinc-100'}`}
                          >
                            {model === 'GPT-5.3-Codex' ? `${model} · Xhigh` : model}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  <button type='button' className='flex items-center justify-center hover:text-zinc-200 transition-colors' aria-label='Settings'>
                    <SlidersHorizontal size={14} strokeWidth={2} />
                  </button>
                </div>

                <button
                  type='submit'
                  className='flex items-center justify-center p-1 text-[#8b949e] hover:text-zinc-200 disabled:cursor-not-allowed disabled:opacity-40 transition-colors'
                  disabled={!draftMessage.trim()}
                  aria-label='Send message'
                >
                  <ArrowUp size={16} strokeWidth={2} />
                </button>
              </div>
            </div>
          </form>
        </div>
      </section>
    </aside>
  )
}

export default ChatSidebar