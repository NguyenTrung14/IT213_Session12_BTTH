package com.example.demo.it213_session12_lt.ai;

import io.modelcontextprotocol.client.McpSyncClient;
import io.modelcontextprotocol.spec.McpSchema;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.tool.ToolCallbackProvider;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@Profile("ai-client")
public class AiBookAssistant {

    private final ChatClient chatClient;
    private final List<McpSyncClient> mcpClients;
    private final ToolCallbackProvider mcpTools;

    public AiBookAssistant(ChatModel chatModel,
                           List<McpSyncClient> mcpClients,
                           ToolCallbackProvider mcpTools) {
        this.chatClient = ChatClient.builder(chatModel).build();
        this.mcpClients = mcpClients;
        this.mcpTools = mcpTools;
    }

    public String ask(String question) {
        McpSyncClient client = mcpClients.stream().findFirst()
                .orElseThrow(() -> new IllegalStateException("No MCP client connection is available"));
        McpSchema.ReadResourceResult resource = client.readResource(
                new McpSchema.ReadResourceRequest("books://inventory"));

        String inventoryJson = resource.contents().stream()
                .filter(McpSchema.TextResourceContents.class::isInstance)
                .map(McpSchema.TextResourceContents.class::cast)
                .map(McpSchema.TextResourceContents::text)
                .findFirst()
                .orElseThrow(() -> new IllegalStateException("The inventory resource returned no text"));

        return chatClient.prompt()
                .system("""
                        Bạn là trợ lý cửa hàng sách. Chỉ trả lời dựa trên dữ liệu MCP Resource được cung cấp.
                        Nếu người dùng yêu cầu xuất báo cáo, hãy gọi tool export_books_report đúng một lần.
                        Trả lời ngắn gọn bằng tiếng Việt và không tự bịa dữ liệu.
                        """)
                .user("Câu hỏi: " + question + "\n\nDữ liệu MCP Resource:\n" + inventoryJson)
                .tools(mcpTools)
                .call()
                .content();
    }
}
