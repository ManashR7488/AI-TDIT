import React from 'react'
import { Group, Panel, Separator } from 'react-resizable-panels'
import { Outlet } from 'react-router-dom'
import ChatSidebar from '../../components/ChatSidebar/ChatSidebar'
import Header from '../../components/Header/Header'



const Layout = ({}) => {
    return (
        <div className='min-h-screen w-full grid grid-rows-[auto_1fr_auto] bg-red-500 text-white'>
            <div className='header w-full min-h-5 bg-black border-b border-zinc-800'>
                <Header />
            </div>
            <Group
                orientation='horizontal'
                className='content w-full h-full bg-zinc-900'
            >
                <Panel defaultSize={75} >
                    <div className='main h-full min-w-0 bg-zinc-900 p-2'>
                        <Outlet />
                    </div>
                </Panel>

                <Separator className='w-1.5 cursor-col-resize bg-zinc-800/90 hover:bg-zinc-700/60 focus:bg-zinc-700 outline-none transition-colors' />

                <Panel defaultSize={25} minSize={"30%"} maxSize={"45%"}> 
                    <div className='sidebar h-full min-w-0 bg-black border-zinc-800 border-l'>
                        <ChatSidebar />
                    </div>
                </Panel>
            </Group>
            <div className='footer w-full min-h-5 bg-black'>

            </div>
        </div>
    )
}

export default Layout