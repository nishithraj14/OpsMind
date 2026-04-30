from services.agent_engine.graph.graph import build_graph


if __name__ == "__main__":
    graph = build_graph()

    input_state = {
        "alert": {
            "service": "payments-service",
            "type": "HighCPU"
        }
    }

    result = graph.invoke(input_state)

    print("\nFINAL RESULT:\n", result)