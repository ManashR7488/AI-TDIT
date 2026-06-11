import React, { useEffect, useRef, useState } from 'react'
import { NavLink } from 'react-router-dom'

const Header = () => {
    const [openMenu, setOpenMenu] = useState(null)
    const menuRef = useRef(null)

    const headerLinks = [
        {
            name: 'File',
            sublinks: [
                { name: 'New File' , link: ''},
                { name: 'Open File...', link: '' },
                { name: 'Save', link: '' },
                { name: 'Save As...', link: '' },
                { name: 'Preferences', link: '/preferences' },
                {name: 'settings', link: '/settings' },
            ],
        },
        {
            name: 'Edit',
            sublinks: [
                { name: 'Undo', link: '' },
                { name: 'Redo', link: '' },
                { name: 'Cut', link: '' },
                { name: 'Copy', link: '' },
                { name: 'Paste', link: '' },
            ],
        },
        {
            name: 'View',
            sublinks: [
                { name: 'Command Palette', link: '' },
                { name: 'Explorer', link: '' },
                { name: 'Search', link: '' },
                { name: 'Terminal', link: '' },
                { name: 'Output', link: '' },
            ],
        },
        {
            name: 'Help',
            sublinks: [
                { name: 'Documentation', link: '' },
                { name: 'Show Tips', link: '' },
                { name: 'Keyboard Shortcuts', link: '' },
                { name: 'Report Issue', link: '' },
                { name: 'About', link: '' },
            ],
        },
    ]

    useEffect(() => {
        const handleOutsideClick = (event) => {
            if (menuRef.current && !menuRef.current.contains(event.target)) {
                setOpenMenu(null)
            }
        }

        const handleEscape = (event) => {
            if (event.key === 'Escape') {
                setOpenMenu(null)
            }
        }

        document.addEventListener('mousedown', handleOutsideClick)
        document.addEventListener('keydown', handleEscape)

        return () => {
            document.removeEventListener('mousedown', handleOutsideClick)
            document.removeEventListener('keydown', handleEscape)
        }
    }, [])

    const handleMenuClick = (menuName) => {
        setOpenMenu((prevMenu) => (prevMenu === menuName ? null : menuName))
    }

    return (
        <div className='h-8 w-full bg-black text-zinc-200'>
            <nav ref={menuRef} className='relative flex h-full items-center gap-0.5 px-2 text-xs'>
                {headerLinks.map((menu) => (
                    <div key={menu.name} className='relative'>
                        <button
                            type='button'
                            onClick={() => handleMenuClick(menu.name)}
                            className='rounded px-2 py-1 hover:bg-zinc-800 data-[open=true]:bg-zinc-800'
                            data-open={openMenu === menu.name}
                            aria-expanded={openMenu === menu.name}
                            aria-haspopup='menu'
                        >
                            {menu.name}
                        </button>

                        {openMenu === menu.name && (
                            <div
                                className='absolute left-0 top-full z-50 mt-1 min-w-44 overflow-hidden rounded border border-zinc-700 bg-zinc-900 py-1 shadow-lg'
                                role='menu'
                            >
                                {menu.sublinks.map((sublink) => (
                                    <NavLink
                                        to={sublink.link}
                                        key={sublink.name}
                                        className='block w-full px-3 py-1.5 text-left text-xs text-zinc-200 hover:bg-zinc-800'
                                        onClick={() => setOpenMenu(null)}
                                    >
                                        {sublink.name}
                                    </NavLink>
                                ))}
                            </div>
                        )}
                    </div>
                ))}
            </nav>
        </div>
    )
}

export default Header