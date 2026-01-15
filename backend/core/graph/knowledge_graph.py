# backend/core/graph/knowledge_graph.py
import networkx as nx
import spacy
from typing import List, Dict, Any
from collections import defaultdict

class KnowledgeGraphBuilder:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.graph = nx.Graph()
        self.entity_counter = defaultdict(int)
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract named entities from text"""
        doc = self.nlp(text)
        entities = []
        
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            })
            self.entity_counter[ent.text] += 1
        
        return entities
    
    def extract_relationships(self, text: str) -> List[Dict[str, Any]]:
        """Simple relationship extraction based on proximity"""
        doc = self.nlp(text)
        entities = [ent for ent in doc.ents]
        relationships = []
        
        # Look for entities in the same sentence
        for sent in doc.sents:
            sent_entities = [ent for ent in entities if ent.start >= sent.start and ent.end <= sent.end]
            
            if len(sent_entities) >= 2:
                # Create relationships between entities in same sentence
                for i in range(len(sent_entities)):
                    for j in range(i + 1, len(sent_entities)):
                        relationships.append({
                            "source": sent_entities[i].text,
                            "target": sent_entities[j].text,
                            "type": "co-occurrence",
                            "context": sent.text,
                            "strength": 1.0
                        })
        
        return relationships
    
    def build_from_documents(self, documents: List[Dict[str, Any]]):
        """Build knowledge graph from multiple documents"""
        for doc in documents:
            doc_id = doc.get("id", "unknown")
            self.graph.add_node(f"doc_{doc_id}", type="document", **doc)
            
            # Extract entities and relationships
            entities = self.extract_entities(doc.get("content", ""))
            relationships = self.extract_relationships(doc.get("content", ""))
            
            # Add entities to graph
            for entity in entities:
                entity_id = f"ent_{entity['text'].replace(' ', '_')}"
                if not self.graph.has_node(entity_id):
                    self.graph.add_node(entity_id, type="entity", **entity)
                
                # Connect entity to document
                self.graph.add_edge(
                    f"doc_{doc_id}",
                    entity_id,
                    type="contains",
                    weight=self.entity_counter[entity['text']]
                )
            
            # Add relationships
            for rel in relationships:
                source_id = f"ent_{rel['source'].replace(' ', '_')}"
                target_id = f"ent_{rel['target'].replace(' ', '_')}"
                
                if self.graph.has_node(source_id) and self.graph.has_node(target_id):
                    if self.graph.has_edge(source_id, target_id):
                        # Increase weight if relationship exists
                        self.graph[source_id][target_id]['weight'] += 1
                    else:
                        self.graph.add_edge(
                            source_id,
                            target_id,
                            type=rel['type'],
                            context=rel['context'],
                            weight=1.0
                        )
    
    def get_connected_concepts(self, concept: str, depth: int = 2) -> Dict[str, Any]:
        """Get concepts connected to a given concept"""
        concept_id = f"ent_{concept.replace(' ', '_')}"
        
        if not self.graph.has_node(concept_id):
            return {"concept": concept, "connections": []}
        
        # Find nodes within specified depth
        connections = []
        for target, data in self.graph[concept_id].items():
            connections.append({
                "target": target.replace("ent_", "").replace("_", " "),
                "relationship": data.get('type', 'unknown'),
                "strength": data.get('weight', 1),
                "context": data.get('context', '')
            })
        
        # Find documents containing this concept
        documents = []
        for doc_node in [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'document']:
            if nx.has_path(self.graph, doc_node, concept_id):
                doc_data = self.graph.nodes[doc_node]
                documents.append({
                    "id": doc_node.replace("doc_", ""),
                    "title": doc_data.get("filename", "Unknown"),
                    "relevance": nx.shortest_path_length(self.graph, doc_node, concept_id)
                })
        
        return {
            "concept": concept,
            "connections": sorted(connections, key=lambda x: x["strength"], reverse=True)[:10],
            "documents": sorted(documents, key=lambda x: x["relevance"])[:5]
        }
    
    def find_contradictions(self) -> List[Dict[str, Any]]:
        """Find potential contradictions in the knowledge graph"""
        contradictions = []
        
        # Look for entities with conflicting relationships
        # This is a simplified version - in production, use LLM
        for node in self.graph.nodes():
            if self.graph.nodes[node].get('type') == 'entity':
                neighbors = list(self.graph.neighbors(node))
                if len(neighbors) >= 2:
                    # Check if this entity connects to multiple document types
                    doc_neighbors = [n for n in neighbors if n.startswith('doc_')]
                    if len(doc_neighbors) >= 2:
                        contradictions.append({
                            "entity": node.replace("ent_", "").replace("_", " "),
                            "in_documents": [n.replace("doc_", "") for n in doc_neighbors],
                            "type": "cross_document_reference"
                        })
        
        return contradictions