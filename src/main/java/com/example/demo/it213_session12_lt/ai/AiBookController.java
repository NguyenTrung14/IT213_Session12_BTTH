package com.example.demo.it213_session12_lt.ai;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/ai")
@Profile("ai-client")
public class AiBookController {

    private final AiBookAssistant assistant;

    public AiBookController(AiBookAssistant assistant) {
        this.assistant = assistant;
    }

    @PostMapping("/ask")
    public AskResponse ask(@Valid @RequestBody AskRequest request) {
        return new AskResponse(assistant.ask(request.question()));
    }

    public record AskRequest(@NotBlank String question) {
    }

    public record AskResponse(String answer) {
    }
}
