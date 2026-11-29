export default function TabBar({ tabs, activeId, onChange }) {
  return (
    <div
      style={{
        display: 'flex',
        gap: 8,
        overflowX: 'auto',
        paddingBottom: 6,
        marginBottom: 14,
        scrollbarWidth: 'none',
      }}
    >
      {tabs.map((tab) => {
        const active = tab.id === activeId;
        return (
          <button
            key={tab.id}
            type="button"
            className={`btn ${active ? 'btn-primary' : 'btn-soft'}`}
            onClick={() => onChange(tab.id)}
            style={{
              whiteSpace: 'nowrap',
              minHeight: 42,
              padding: '8px 14px',
              fontSize: '0.92rem',
            }}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}
