import { isPlainLeftClick } from '../services/router';

export default function TabBar({ tabs, activeId, onChange, getHref }) {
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
        const style = {
          whiteSpace: 'nowrap',
          minHeight: 42,
          padding: '8px 14px',
          fontSize: '0.92rem',
        };
        const className = `btn ${active ? 'btn-primary' : 'btn-soft'}`;

        if (getHref) {
          return (
            <a
              key={tab.id}
              href={getHref(tab.id)}
              className={className}
              style={style}
              onClick={(e) => {
                if (isPlainLeftClick(e)) {
                  e.preventDefault();
                  onChange(tab.id);
                }
              }}
            >
              {tab.label}
            </a>
          );
        }

        return (
          <button
            key={tab.id}
            type="button"
            className={className}
            onClick={() => onChange(tab.id)}
            style={style}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}
