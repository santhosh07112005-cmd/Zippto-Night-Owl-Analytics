import streamlit as st


def apply_dashboard_styles() -> None:
    st.html(
        """
        <style>
        .stApp {
            background-image:
                radial-gradient(
                    ellipse at 8% 4%,
                    rgba(91, 91, 214, 0.20),
                    transparent 34%
                ),
                radial-gradient(
                    ellipse at 92% 12%,
                    rgba(22, 135, 232, 0.15),
                    transparent 32%
                ),
                radial-gradient(
                    ellipse at 82% 92%,
                    rgba(21, 155, 119, 0.16),
                    transparent 34%
                ),
                radial-gradient(
                    ellipse at 14% 84%,
                    rgba(216, 86, 165, 0.08),
                    transparent 32%
                );
            background-attachment: fixed;
            background-repeat: no-repeat;
            background-size: 118% 118%;
            animation: night-owl-glow-drift 28s ease-in-out infinite alternate;
        }

        @keyframes night-owl-glow-drift {
            from {
                background-position: 0% 0%, 100% 0%, 100% 100%, 0% 100%;
            }
            to {
                background-position: 8% 6%, 92% 10%, 92% 90%, 10% 92%;
            }
        }

        .st-key-dashboard_surface {
            background:
                radial-gradient(
                    ellipse at 8% 0%,
                    rgba(83, 104, 232, 0.15),
                    transparent 34%
                ),
                radial-gradient(
                    ellipse at 96% 18%,
                    rgba(24, 169, 153, 0.13),
                    transparent 32%
                ),
                radial-gradient(
                    ellipse at 22% 86%,
                    rgba(216, 86, 165, 0.06),
                    transparent 34%
                );
            border-radius: 1.25rem;
            padding: clamp(0.75rem, 2vw, 1.5rem);
        }

        .st-key-dashboard_hero {
            background:
                radial-gradient(
                    circle at 12% 18%,
                    rgba(255, 255, 255, 0.15),
                    transparent 32%
                ),
                radial-gradient(
                    circle at 88% 82%,
                    rgba(45, 212, 191, 0.22),
                    transparent 34%
                ),
                linear-gradient(125deg, #293779 0%, #4b4aa8 56%, #147e85 100%);
            border: 1px solid rgba(255, 255, 255, 0.24);
            border-radius: 1.35rem;
            box-shadow: 0 16px 36px rgba(36, 48, 112, 0.18);
            isolation: isolate;
            margin-bottom: 1rem;
            overflow: hidden;
            padding: clamp(1.5rem, 4vw, 2.5rem) 1.35rem;
            position: relative;
            scroll-margin-top: 5rem;
            text-align: center;
        }

        .st-key-dashboard_hero::before {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 240'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop stop-color='%23fbbf24'/%3E%3Cstop offset='.52' stop-color='%23fb7185'/%3E%3Cstop offset='1' stop-color='%2367e8f9'/%3E%3C/linearGradient%3E%3Cmask id='m'%3E%3Crect width='240' height='240' fill='white'/%3E%3Ccircle cx='150' cy='76' r='66' fill='black'/%3E%3C/mask%3E%3C/defs%3E%3Ccircle cx='102' cy='134' r='78' fill='url(%23g)' mask='url(%23m)'/%3E%3Cpath d='M177 47l8 19 19 8-19 8-8 19-8-19-19-8 19-8z' fill='%23ffffff'/%3E%3Ccircle cx='190' cy='133' r='7' fill='%23fbbf24'/%3E%3Ccircle cx='151' cy='34' r='5' fill='%2367e8f9'/%3E%3C/svg%3E");
            background-position: center;
            background-repeat: no-repeat;
            background-size: contain;
            content: "";
            height: min(17rem, 42vw);
            opacity: 0.38;
            pointer-events: none;
            position: absolute;
            right: clamp(1rem, 8vw, 7rem);
            top: 50%;
            transform: translateY(-50%);
            width: min(17rem, 42vw);
            z-index: 0;
        }

        .st-key-dashboard_hero > div {
            position: relative;
            z-index: 1;
        }

        .st-key-dashboard_hero h1 {
            align-items: center;
            color: #f8faff !important;
            display: flex;
            font-size: clamp(2rem, 4vw, 2.8rem);
            gap: 0.8rem;
            justify-content: center;
            margin-bottom: 0.45rem;
            text-align: center;
        }

        .st-key-dashboard_hero [data-testid="stHeadingIconWrapper"] {
            align-items: center;
            background: linear-gradient(145deg, #7154e8, #d04f9a 48%, #0d9294);
            border-radius: 1rem;
            box-shadow: 0 8px 20px rgba(13, 24, 74, 0.3);
            display: inline-flex;
            height: 3.2rem;
            justify-content: center;
            width: 3.2rem;
        }

        .st-key-dashboard_hero [data-testid="stHeadingIcon"] {
            color: #ffffff !important;
            font-size: 1.8rem !important;
        }

        .st-key-dashboard_hero p {
            color: #e5edff !important;
            font-size: 1rem;
            line-height: 1.5;
            margin-left: auto;
            margin-right: auto;
            max-width: 70rem;
            text-align: center;
        }

        @media (max-width: 800px) {
            .st-key-dashboard_hero::before {
                opacity: 0.16;
                right: 0.5rem;
                width: 9rem;
            }
        }

        .st-key-dashboard_surface [data-testid="stWidgetLabel"] *,
        .st-key-dashboard_surface [role="radio"],
        .st-key-dashboard_surface [role="radio"] *,
        .st-key-dashboard_surface button,
        .st-key-dashboard_surface button * {
            font-weight: 700 !important;
        }

        @media (prefers-reduced-motion: reduce) {
            .stApp {
                animation: none;
            }
        }
        </style>
        """
    )
