import json
import os

import requests
import streamlit as st

st.set_page_config(page_title="Sales Force Agent", layout="wide")

DEFAULT_API_URL = os.getenv("AGENT_API_URL", "http://127.0.0.1:8080/agent/run")


def json_to_markdown(data, level: int = 0) -> list[str]:
    indent = "  " * level

    if isinstance(data, dict):
        if not data:
            return [f"{indent}- *(empty)*"]

        lines = []
        ordered_items = list(data.items())
        fit_score_item = None

        for index, (key, value) in enumerate(ordered_items):
            normalized_key = str(key).lower()
            if normalized_key == "fit_score":
                fit_score_item = (key, value)
                break

        if fit_score_item is not None:
            key, value = fit_score_item
            lines.append(f"{indent}## 🎯 Fit Score: **{value}/10**")

        for key, value in ordered_items:
            normalized_key = str(key).lower()
            if normalized_key == "fit_score":
                continue

            label = str(key).replace("_", " ").replace("-", " ").title()

            if isinstance(value, (dict, list)):
                if isinstance(value, list) and value and all(not isinstance(item, (dict, list)) for item in value):
                    lines.append(f"{indent}- **{label}**: {', '.join(str(item) for item in value)}")
                else:
                    lines.append(f"{indent}{'#' * min(level + 2, 6)} {label}")
                    lines.extend(json_to_markdown(value, level + 1))
            else:
                lines.append(f"{indent}- **{label}**: {value}")
        return lines

    if isinstance(data, list):
        if not data:
            return [f"{indent}- *(empty list)*"]

        if all(not isinstance(item, (dict, list)) for item in data):
            return [f"{indent}- {item}" for item in data]

        lines = []
        for index, item in enumerate(data, start=1):
            if isinstance(item, (dict, list)):
                lines.append(f"{indent}### Item {index}")
                lines.extend(json_to_markdown(item, level + 1))
            else:
                lines.append(f"{indent}- {item}")
        return lines

    return [f"{indent}- {data}"]


def render_result_as_markdown(result) -> str:
    if isinstance(result, str):
        return result

    return "\n".join(json_to_markdown(result))


def stream_agent_run(api_url: str, company_details: str, product_description: str):
    response = requests.post(
        api_url,
        json={"company_details": company_details, "product_description": product_description},
        stream=True,
        timeout=1200,
    )
    response.raise_for_status()

    event_name = None
    event_data = None

    for raw_line in response.iter_lines(decode_unicode=True):
        if not raw_line:
            continue

        if raw_line.startswith("event: "):
            event_name = raw_line.replace("event: ", "", 1).strip()
        elif raw_line.startswith("data: "):
            payload = raw_line.replace("data: ", "", 1).strip()
            try:
                event_data = json.loads(payload)
            except json.JSONDecodeError:
                event_data = {"message": payload}

            if event_name:
                yield event_name, event_data


def _preview_text(text: str, limit: int = 180) -> str:
    if not text:
        return ""
    cleaned = " ".join(str(text).split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3] + "..."


def main():
    st.title("Sales Force Agent")
    st.caption("Enter company details and product description, then run the analysis to view the generated summary.")
    company_details = st.text_area(
        "Company details",
        placeholder="Paste company information, website, or lead details here",
        height=180,
    )
    product_description = st.text_area(
        "Product description",
        placeholder="Describe the product or solution you want the agent to evaluate against",
        height=180,
    )

    if st.button("Run analysis", type="primary"):
        if not company_details.strip() or not product_description.strip():
            st.warning("Please fill both the company details and product description fields.")
            return

        st.success("Starting analysis...")

        with st.expander("Live steps", expanded=True):
            final_result = None
            for event_name, event_data in stream_agent_run(
                DEFAULT_API_URL,
                company_details,
                product_description,
            ):
                if event_name == "thinking":
                    message = event_data.get("message", "")
                    last_message = event_data.get("last_message", {})
                    content = last_message.get("content") or ""
                    preview = _preview_text(content or message)

                    if preview:
                        st.markdown(f"{preview}")
                        # st.markdown(f"**🔎 {event_data.get('node', 'Agent')}:** {preview}")
                    else:
                        st.write(f"{message}")
                elif event_name == "done" and event_data.get("result"):
                    final_result = event_data.get("result")
                    st.success("Analysis completed")
                    st.markdown(render_result_as_markdown(final_result))

            if final_result is None:
                st.warning("No final summary was returned.")

        st.divider()
        st.subheader("Generated summary")
        if final_result:
            st.markdown(render_result_as_markdown(final_result))
        else:
            st.write("No result available.")


if __name__ == "__main__":
    main()
