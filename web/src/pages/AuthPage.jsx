import { useState } from 'react';
import { Eye, EyeOff, LogIn, UserPlus } from 'lucide-react';
import { API_URL } from '../config/api';
import { loginStudent, registerStudent } from '../services/sheetApi';

export default function AuthPage({ onAuthSuccess }) {
  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [username, setUsername] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [classCode, setClassCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res =
        mode === 'login'
          ? await loginStudent({ username, password })
          : await registerStudent({ username, fullName, password, classCode });

      onAuthSuccess({
        user: res.user,
        password: password.trim(),
        progress: res.progress || {},
        aiEnabled: Boolean(res.aiEnabled),
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const inputStyle = {
    width: '100%',
    minHeight: 48,
    padding: '10px 14px',
    borderRadius: 12,
    border: '1.5px solid var(--border-light)',
    fontSize: '1rem',
    fontFamily: 'inherit',
    backgroundColor: '#FAF8F5',
  };

  return (
    <main className="container" style={{ maxWidth: 460, paddingTop: 32 }}>
      <div className="card" style={{ marginBottom: 16, background: 'var(--primary)', color: '#FAF8F5' }}>
        <h1 style={{ margin: 0, fontSize: '1.35rem' }}>Tiếng Hàn Giao Tiếp Sơ Cấp 1</h1>
        <p style={{ margin: '6px 0 0', fontSize: '0.95rem', opacity: 0.9 }}>
          Đăng nhập để lưu tiến độ học và làm bài tập
        </p>
      </div>

      {!API_URL && (
        <div
          className="card"
          style={{
            marginBottom: 16,
            background: '#FFF5F2',
            borderColor: 'var(--accent-alert)',
            fontSize: '0.9rem',
          }}
        >
          <strong>Lưu ý cho Giáo viên:</strong> Chưa gắn đường dẫn Google Apps Script vào{' '}
          <code>web/src/config/api.js</code> (hoặc <code>VITE_API_URL</code>). Xem hướng dẫn trong{' '}
          <code>backend/SETUP_GOOGLE_SHEET.md</code>.
        </div>
      )}

      <div className="card">
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, marginBottom: 18 }}>
          <button
            type="button"
            className={`btn ${mode === 'login' ? 'btn-primary' : 'btn-soft'}`}
            onClick={() => {
              setMode('login');
              setError('');
            }}
          >
            <LogIn size={18} /> Đăng nhập
          </button>
          <button
            type="button"
            className={`btn ${mode === 'register' ? 'btn-primary' : 'btn-soft'}`}
            onClick={() => {
              setMode('register');
              setError('');
            }}
          >
            <UserPlus size={18} /> Đăng ký
          </button>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 14 }}>
          {mode === 'register' && (
            <div>
              <label style={{ display: 'block', fontWeight: 600, marginBottom: 6 }}>
                Họ và tên đầy đủ
              </label>
              <input
                style={inputStyle}
                placeholder="Ví dụ: Nguyễn Văn An"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>
          )}

          <div>
            <label style={{ display: 'block', fontWeight: 600, marginBottom: 6 }}>
              Tên đăng nhập (viết liền không dấu)
            </label>
            <input
              style={inputStyle}
              placeholder="Ví dụ: nguyenvanan"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoCapitalize="none"
              required
            />
          </div>

          <div>
            <label style={{ display: 'block', fontWeight: 600, marginBottom: 6 }}>Mật khẩu</label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPassword ? 'text' : 'password'}
                style={{ ...inputStyle, paddingRight: 46 }}
                placeholder="Nhập mật khẩu"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword((s) => !s)}
                style={{
                  position: 'absolute',
                  right: 10,
                  top: '50%',
                  transform: 'translateY(-50%)',
                  padding: 6,
                  color: 'var(--text-muted)',
                }}
                title={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
              >
                {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
              </button>
            </div>
          </div>

          {mode === 'register' && (
            <div>
              <label style={{ display: 'block', fontWeight: 600, marginBottom: 6 }}>
                Mã lớp (do giáo viên cung cấp)
              </label>
              <input
                style={inputStyle}
                placeholder="Nhập mã lớp để đăng ký"
                value={classCode}
                onChange={(e) => setClassCode(e.target.value)}
                required
              />
            </div>
          )}

          {error && (
            <div style={{ color: 'var(--accent-alert)', fontWeight: 600, fontSize: '0.92rem' }}>
              {error}
            </div>
          )}

          <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: '100%' }}>
            {loading
              ? 'Đang xử lý...'
              : mode === 'login'
              ? 'Vào học ngay'
              : 'Tạo tài khoản & Vào học'}
          </button>
        </form>
      </div>
    </main>
  );
}
