*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT8_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_4}    SSS_FCT8_REQ_022
${exigences_cas_7}    SSS_FCT8_REQ_018, SSS_FCT8_REQ_093

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: SSS_FCT8_REQ_070
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_FCT8_REQ_093
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 3
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT8_REQ_105
    ...    @writingStatus: relu
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 4
    Documentation    @requirements: ${exigences_cas_4}
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT8_REQ_086
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_FCT8_REQ_060 SSS_FCT8_REQ_054
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    Contrôler les journaux
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_7}
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Provoquer le cas dégradé

Rejouer la séquence opérateur 8
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT8_REQ_110
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 9
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT8_REQ_054 SSS_FCT8_REQ_110
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
