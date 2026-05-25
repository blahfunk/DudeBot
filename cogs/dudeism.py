import discord
from discord.ext import commands
import database
import re
import random
import os
import json

class Dudeism(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.script_dialogues = []
        self.script_sentences = []
        
        # Load parsed screenplay script on startup
        script_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'script_parsed.json')
        if os.path.exists(script_path):
            try:
                with open(script_path, 'r', encoding='utf-8') as f:
                    dialogues = json.load(f)
                    for idx, d in enumerate(dialogues):
                        self.script_dialogues.append({
                            "index": idx,
                            "character": d["character"],
                            "text": d["text"],
                            "normalized": self.normalize_text(d["text"])
                        })
                        
                        # Split the dialogue text into individual sentences
                        dialogue_sentences = self.split_sentences(d["text"])
                        num_sentences = len(dialogue_sentences)
                        for s_idx, s_text in enumerate(dialogue_sentences):
                            norm_s = self.normalize_text(s_text)
                            norm_words = norm_s.split()
                            self.script_sentences.append({
                                "dialogue_index": idx,
                                "sentence_index": s_idx,
                                "total_sentences": num_sentences,
                                "text": s_text,
                                "normalized_words": norm_words,
                                "all_sentences_in_block": dialogue_sentences
                            })
                print(f"Dudeism Cog: Loaded {len(self.script_dialogues)} screenplay lines and {len(self.script_sentences)} sentences.")
            except Exception as e:
                print(f"Error loading parsed script: {e}")
        else:
            print("Warning: script_parsed.json not found in data/ directory.")

    def normalize_text(self, text):
        """Converts to lowercase, strips punctuation, and compresses whitespace."""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def split_sentences(self, text):
        """Splits text by typical sentence punctuation or double dashes, followed by spaces or line ends."""
        sentences = re.split(r'(?:[.!?]+\s+)|(?:[.!?]+$)|(?:--\s*)|(?:--$)', text)
        return [s.strip() for s in sentences if s.strip()]

    @commands.Cog.listener()
    async def on_message(self, message):
        # Ignore messages from bots
        if message.author.bot:
            return

        # Check global off
        global_reply = await database.get_config('global_reply_enabled', 'true')
        if global_reply.lower() == 'false':
            return
            
        # Check ignore list
        ignored = await database.get_config('ignored_nicks', '')
        ignored_list = ignored.split(',') if ignored else []
        display_name = getattr(message.author, 'display_name', message.author.name)
        if display_name in ignored_list:
            return

        # Check if movie quoting feature is enabled (defaults to true)
        quotes_enabled = await database.get_config('movie_quotes_enabled', 'true')
        
        matched_movie_quote = False
        if quotes_enabled.lower() == 'true' and self.script_sentences:
            quote_chance_str = await database.get_config('movie_quote_chance', '100')
            try:
                quote_chance = float(quote_chance_str)
            except ValueError:
                quote_chance = 100.0
                
            if random.uniform(0, 100) <= quote_chance:
                U = self.normalize_text(message.content).split()
                if len(U) >= 3:
                    matches = []
                    for s in self.script_sentences:
                        W_S = s["normalized_words"]
                        if len(W_S) < 3:
                            continue
                        
                        # Check if ANY 3-word contiguous sequence from W_S appears in U
                        match_found = False
                        for j in range(len(W_S) - 2):
                            trigram = W_S[j:j+3]
                            for i in range(len(U) - 2):
                                if U[i:i+3] == trigram:
                                    matches.append(s)
                                    match_found = True
                                    break
                            if match_found:
                                break
                    
                    if matches:
                        # Choose one completely at random
                        match = random.choice(matches)
                        d_idx = match["dialogue_index"]
                        s_idx = match["sentence_index"]
                        total_sentences = match["total_sentences"]
                        
                        # If the matched sentence is NOT the last one in its dialogue block
                        if s_idx + 1 < total_sentences:
                            # Reply with all remaining sentences of that block
                            remaining_sentences = match["all_sentences_in_block"][s_idx + 1:]
                            reply = " ".join(remaining_sentences)
                        else:
                            # Reply with the entire next dialogue block
                            if d_idx + 1 < len(self.script_dialogues):
                                next_d = self.script_dialogues[d_idx + 1]
                                reply = next_d['text']
                            else:
                                reply = None
                        
                        if reply:
                            await message.channel.send(reply)
                            matched_movie_quote = True

        if matched_movie_quote:
            return # Skip the standard triggers if we matched a movie quote

        # Fetch knowledge from database to check for triggers
        knowledge_entries = await database.get_all_knowledge()
        
        content_lower = message.content.lower()
        
        for entry in knowledge_entries:
            trigger = entry['trigger_phrase']
            if not trigger:
                continue
                
            # If the trigger phrase is found in the message
            if re.search(r'\b' + re.escape(trigger.lower()) + r'\b', content_lower):
                await message.channel.send(entry['response'])
                break # Only respond once per message

    @commands.command(name='moviequotes')
    @commands.has_permissions(manage_messages=True)
    async def toggle_movie_quotes(self, ctx, option: str = None):
        """Toggles or checks the movie quoting auto-responder. Usage: ^moviequotes [on/off]"""
        if option is None:
            current = await database.get_config('movie_quotes_enabled', 'true')
            status = "ENABLED" if current.lower() == 'true' else "DISABLED"
            await ctx.send(f"Movie quoting auto-responder is currently **{status}**.")
            return

        option_lower = option.lower()
        if option_lower in ['on', 'enable', 'true', 'yes', '1']:
            await database.set_config('movie_quotes_enabled', 'true')
            await ctx.send("Movie quoting auto-responder has been **ENABLED**.")
        elif option_lower in ['off', 'disable', 'false', 'no', '0']:
            await database.set_config('movie_quotes_enabled', 'false')
            await ctx.send("Movie quoting auto-responder has been **DISABLED**.")
        else:
            await ctx.send("Invalid option. Use `on` or `off` (e.g. `^moviequotes off`).")

    @commands.command(name='addquote')
    @commands.has_permissions(manage_messages=True)
    async def add_quote(self, ctx, trigger: str, *, response: str):
        """Adds a new trigger phrase and response to the bot's knowledge."""
        await database.add_knowledge('quote', trigger, response)
        await ctx.send(f"Added quote. When someone says `{trigger}`, I will respond with `{response}`.")
        
    @commands.command(name='quote')
    async def random_quote(self, ctx):
        """Gets a random quote from the bot's knowledge."""
        knowledge_entries = await database.get_all_knowledge()
        if not knowledge_entries:
            await ctx.send("The dude abides... but I don't have any quotes yet.")
            return
            
        entry = random.choice(knowledge_entries)
        await ctx.send(entry['response'])

async def setup(bot):
    await bot.add_cog(Dudeism(bot))

