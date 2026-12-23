import { Link } from "react-router-dom";

export default function Dashboard() {
    return (
        <>
        <header className="dashboard-header">
            <nav className="dashboard-navigation" aria-label="Main navigation">
            <Link to="/movies">Movies</Link>
            <Link to="/showtimes">Showtimes</Link>
            <Link to="/my-tickets">My Tickets</Link>
            <Link to="/admin">Admin</Link>
            </nav>
        </header>
        <main>
            <h1>Hello World</h1>
            <p>this is some sample text to see if it renders to the screen.</p>
        </main>
        </>
    );
}