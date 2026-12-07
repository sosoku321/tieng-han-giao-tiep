import { isPlainLeftClick } from '../services/router';

export default function TabBar({ tabs, activeId, onChange, getHref }) {
  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: 8,
        marginBottom: 14,
      }}
    >
      {tabs.map((tab) => {
        const active = tab.id === activeId;
        const style = {
          minHeight: 40,
          padding: '7px 12px',
          fontSize: '0.88rem',
          flex: '0 1 auto',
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
