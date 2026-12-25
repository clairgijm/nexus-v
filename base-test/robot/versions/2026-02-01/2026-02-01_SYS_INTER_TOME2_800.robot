*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME2_800
...    @author: C. Bernard
...    @writingStatus: en cours
...    @comment: à rejouer après chaque livraison
...    @requirements: ${exigences_cas_1}, SSS_TOME2_REQ_054, SSS_TOME3_REQ_111, SSS_TOME3_REQ_106,
...    SSS_TOME3_REQ_047
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME3_REQ_113, SSS_TOME2_REQ_054

*** Test Cases ***
Rejouer la séquence opérateur 1
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 2
    Rejouer la séquence opérateur
    Contrôler les journaux    requirements=SSS_TOME2_REQ_054,SSS_TOME3_REQ_111
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 3
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_111
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
    Rejouer la séquence opérateur    requirements=SSS_TOME3_REQ_106

Rejouer la séquence opérateur 5
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_047    timeout=30

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
