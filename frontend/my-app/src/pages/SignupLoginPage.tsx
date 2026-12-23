import SignupForm from "../components/SignupForm";
import LoginForm from "../components/LoginForm";
import "./access.css";

export default function SignupLoginPage() {

    function navigateToDashboard() {
        window.location.href = "Dashboard.tsx"
    }
    return (
        <>
            <div className="user-access-forms-container">
                <SignupForm />
                <LoginForm />
                <button onClick={navigateToDashboard}>⬅</button>
            </div>
        </>
    );
}