"""
Fichier séparé pour la fonction d'extraction du prompt depuis une image PNG.
"""
from __future__ import annotations
from PIL import Image
import json

def load_image_prompt(image_path: str) -> str:
    """
    Lit le fichier image au format PNG et
    récupère le prompt ComfyUI stocké dans les métadonnées (structure nested workflow).

    :param image_path: Chemin vers le fichier image PNG.
    :return: Le prompt extrait ou chaîne vide si introuvable.
    """

    def str_to_json(s: str) -> dict:
        if isinstance(s, str):
            try:
                info: dict = json.loads(s)
            except Exception:
                # Ce n'est pas du JSON, on retourne un dictionnaire vide
                return {}
        return info        
    prompt : str = ""
    try:
        img = Image.open(image_path)

        if 'prompt' in img.info:
            raw_info = img.info.get('prompt')
            info = str_to_json(raw_info) if isinstance(raw_info, str) else raw_info

            for node_data in info.values():
                if not isinstance(node_data, dict): continue
                class_type = node_data.get('class_type', '')
                if class_type == 'CLIPTextEncode':
                    if '_meta' in node_data.keys():
                        title: str =node_data.get('_meta').get('title')
                        if 'Positive' in title:
                            prompt = node_data.get('inputs').get('text')
                            if len(prompt) > 0:  
                                return prompt
                    else:                            
                        prompt = node_data.get('inputs').get('text')
                        if len(prompt) > 0:  
                            return prompt
                #'class_type': 'PrimitiveStringMultiline', '_meta': {'title': 'PROMPT'}}
                if class_type == 'PrimitiveStringMultiline':
                    if '_meta' in node_data.keys():
                        title: str =node_data.get('_meta').get('title')
                        if 'PROMPT' in title:
                            prompt = node_data.get('inputs').get('value')
                            if len(prompt) > 0:  
                                return prompt
                    else:                            
                        prompt = node_data.get('inputs').get('text')
                        if len(prompt) > 0:  
                            return prompt
        if ('workflow' in img.info) and (len(prompt)==0):
            raw_info = img.info.get('workflow') 
            info = str_to_json(raw_info) if isinstance(raw_info, str) else raw_info

            # À ce stade, info est supposé être un dict
            nodes = info.get('nodes', '')
            # Recherchez un nœud CLIPTextEncode
            for node_data in nodes:
                if not isinstance(node_data, dict): continue
                class_type = node_data.get('type', '')
                if class_type == 'CLIPTextEncode':
                    widgets = node_data.get('widgets_values')
                    if isinstance(widgets, list) and widgets:
                        if isinstance(widgets[0], str):
                            return prompt

        if ('parameters' in img.info) and (len(prompt)==0):
            info : str = img.info.get("parameters")
            token_list : list[str] = info.split("\n")
            return token_list[0]

    except Exception:
        return prompt

        
if __name__ == '__main__':
    prompt : str = load_image_prompt("./images/image__00003_.png")
    print(prompt)
