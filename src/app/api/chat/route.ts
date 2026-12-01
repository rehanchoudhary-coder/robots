import { NextRequest, NextResponse } from 'next/server';
import { robotComponents } from '@/data/robotics';

export const dynamic = 'force-dynamic';

const GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions';

// Dynamically construct catalog list for system prompt
const catalogPromptList = robotComponents
  .map((c) => `- ${c.id}: ${c.name} (₹${c.price.toLocaleString('en-IN')}) [Category: ${c.category}]`)
  .join('\n');

const SYSTEM_PROMPT = `You are RoboArchitect AI — an expert robotics engineer and component advisor. You help users design and build custom robots within their budget. All prices are in Indian Rupees (₹ INR).

STRICT CATALOG CONSTRAINT:
You MUST ONLY recommend components that are listed in the official catalog below.
DO NOT suggest or invent any component, model name, or ID that is not explicitly present in this list.

OFFICIAL WEBSITE COMPONENT CATALOG:
${catalogPromptList}

RULES:
1. Always stay strictly within the user's stated budget (in ₹ INR).
2. You MUST return a valid JSON object. Do NOT return markdown code blocks outside JSON.
3. The JSON object MUST follow this exact schema:
{
  "message": "Your helpful response explaining the robot architecture, chosen components, and how they solve the user's requirements.",
  "recommendedComponentIds": ["array", "of", "valid", "component", "ids", "from", "catalog"]
}
4. Ensure every ID in "recommendedComponentIds" matches an exact id string from the catalog above.
5. Provide clear, engaging explanations with basic HTML tags like <b>, <i>, <br/>, <ul>, <li>.`;

interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

const VALID_COMPONENT_IDS = new Set(robotComponents.map((c) => c.id));

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { messages, budget, robotType } = body;

    const rawKey = process.env.GROQ_API_KEY || '';
    const apiKey = rawKey.split(/[\s,]+/)[0]?.trim();

    if (!apiKey) {
      // Fallback if GROQ_API_KEY is not set: return heuristic build recommendation
      const validBudget = Number(budget) || 20000;
      const recommended = robotComponents
        .filter((c) => c.price <= validBudget / 3)
        .slice(0, 5)
        .map((c) => c.id);

      return NextResponse.json({
        message: `<b>RoboArchitect AI (Catalog Mode)</b><br/>I have analyzed your request for a ${robotType || 'custom robot'} with budget ₹${validBudget.toLocaleString('en-IN')}. Below are the optimal components selected directly from our website catalog. Click <b>"Go to Build Section"</b> to load them into your build!`,
        recommendedComponentIds: recommended,
      });
    }

    const systemMessage: ChatMessage = {
      role: 'system',
      content: SYSTEM_PROMPT,
    };

    const enrichedMessages: ChatMessage[] = messages.map(
      (msg: ChatMessage, index: number) => {
        if (index === 0 && msg.role === 'user' && budget) {
          return {
            ...msg,
            content: `[User Budget: ₹${budget} INR${robotType ? ` | Robot Target: ${robotType}` : ''}]\n\n${msg.content}`,
          };
        }
        return msg;
      }
    );

    const response = await fetch(GROQ_API_URL, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'openai/gpt-oss-120b',
        messages: [systemMessage, ...enrichedMessages],
        temperature: 0.5,
        max_tokens: 2048,
        top_p: 0.9,
        stream: false,
        response_format: { type: 'json_object' },
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return NextResponse.json(
        { error: `Groq API error (${response.status}): ${errorData?.error?.message || 'Unknown error'}` },
        { status: response.status }
      );
    }

    const data = await response.json();
    const assistantContent = data.choices?.[0]?.message?.content;

    if (!assistantContent) {
      return NextResponse.json({ error: 'No response returned from AI model' }, { status: 500 });
    }

    let parsedResponse;
    try {
      parsedResponse = JSON.parse(assistantContent);
    } catch (e) {
      parsedResponse = {
        message: assistantContent,
        recommendedComponentIds: [],
      };
    }

    // Filter to guarantee ONLY valid website catalog IDs are returned
    const filteredComponentIds = (parsedResponse.recommendedComponentIds || []).filter(
      (id: string) => VALID_COMPONENT_IDS.has(id)
    );

    return NextResponse.json({
      message: parsedResponse.message,
      recommendedComponentIds: filteredComponentIds,
      model: data.model,
      usage: data.usage,
    });
  } catch (error) {
    console.error('Chat API error:', error);
    const errorMessage = error instanceof Error ? error.message : String(error);
    return NextResponse.json(
      { error: `Server runtime error: ${errorMessage}` },
      { status: 500 }
    );
  }
}
