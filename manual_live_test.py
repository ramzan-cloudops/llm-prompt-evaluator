import json

from evaluator.main import evaluate_student


STUDENT_ID = "LIVE-TEST-001"

STUDENT_PROMPT = """
Computer Science

Act as a senior systems architect with experience in
flood early-warning systems, distributed systems, and
public safety applications.

Design a reliable flood early-warning and evacuation
support system for the Sohanabad community. The system
must help residents receive timely warnings and make
informed evacuation decisions during flood emergencies.

First, analyze the available scenario information.
Separate confirmed facts from unknown information.
Do not assume that the reported sensor failures or
communication problems have a single confirmed root cause.
Identify what additional information is needed before
finalizing the architecture.

Consider a distributed architecture with river-level
sensors, local processing gateways, a central monitoring
service, and multiple warning delivery channels.
Explain how these components communicate and how the
system behaves when internet connectivity is unavailable.

Evaluate whether edge processing, cloud services, or a
hybrid architecture is most appropriate. Consider sensor
reliability, data validation, latency, scalability,
maintenance, and operational costs.

The system must support Urdu, Saraiki, and other locally
used languages. Warning messages should be understandable
to people with different literacy levels. Consider elderly
residents, children, people with disabilities, and families
without smartphones.

Identify stakeholders, including residents, emergency
responders, local authorities, and system operators.
Discuss conflicts between early warnings, false alarms,
public trust, evacuation capacity, and limited resources.

Include security and privacy considerations. Explain how
to protect sensor data, communication channels, and
administrative access. Consider authentication, access
control, data integrity, and secure backups.

Propose an evaluation strategy using measurable indicators
such as warning delivery time, sensor availability,
false alarm rate, system recovery time, and successful
message delivery. Explain how these indicators can be
tested under normal and failure conditions.

Discuss the limitations of sensors, communication
networks, prediction models, and automated decision-making.
Do not present predictions as guaranteed outcomes.
Human emergency authorities must retain responsibility
for evacuation decisions.

Identify appropriate tools and technologies for monitoring,
deployment, testing, and infrastructure management.
Explain why each tool is needed and acknowledge its
limitations.

Present the final design with these sections:
1. Problem analysis and assumptions.
2. Proposed architecture and component responsibilities.
3. Communication and failure-handling strategy.
4. Safety, security, and stakeholder considerations.
5. Testing and evaluation metrics.
6. Tools, limitations, and unresolved questions.

Clearly identify any information that remains uncertain
and list the questions that should be answered before
implementation.
"""


def main():
    print("Starting live Gemini evaluation...")
    print("Student ID:", STUDENT_ID)
    print("Prompt word count:", len(STUDENT_PROMPT.split()))
    print("Sending evaluation request to Gemini...\n")

    result = evaluate_student(
        STUDENT_ID,
        STUDENT_PROMPT,
    )

    print("\n========== EVALUATION RESULT ==========\n")

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
        )
    )

    print("\n========== SUMMARY ==========\n")

    evaluation = result["evaluation"]

    print("Student ID:", evaluation["student_id"])
    print("Total Marks:", evaluation["total"])
    print("Performance Band:", evaluation["band"])
    print("GA Attainment:", evaluation["ga_attained"])
    print("Moderation:", result["moderation"])


if __name__ == "__main__":
    main()