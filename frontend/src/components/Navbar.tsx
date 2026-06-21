import type { User } from "../types/auth";

type NavbarProps = {
  user: User | null;
  onLogout: () => void;
};

export function Navbar({ user, onLogout }: NavbarProps): JSX.Element {
  return (
    <header className="navbar">
      <div>
        <h1 className="brand">TaskFlow</h1>
        <p className="muted">Simple task manager</p>
      </div>
      <div className="navbar-actions">
        {user ? <span className="user-pill">{user.email}</span> : null}
        <button type="button" className="button button-secondary" onClick={onLogout}>
          Logout
        </button>
      </div>
    </header>
  );
}