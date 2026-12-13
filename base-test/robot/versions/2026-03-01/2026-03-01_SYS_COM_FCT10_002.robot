*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT10_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_FCT10_REQ_102
${exigences_cas_2}    SSS_FCT10_REQ_049 SSS_FCT10_REQ_002 SSS_FCT10_REQ_102
${exigences_cas_4}    SSS_FCT10_REQ_023
${exigences_cas_7}    SSS_FCT10_REQ_062 SSS_FCT10_REQ_010
${exigences_cas_9}    SSS_FCT10_REQ_010

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: ${exigences_cas_1} SSS_FCT10_REQ_030
    Contrôler les journaux
    Provoquer le cas dégradé

Rejouer la séquence opérateur 2
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT10_REQ_047 SSS_FCT10_REQ_082 SSS_FCT10_REQ_049
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4} SSS_FCT10_REQ_021
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 5
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT10_REQ_054 SSS_FCT10_REQ_085
    Contrôler les journaux
    Provoquer le cas dégradé

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_FCT10_REQ_104
    ...    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Contrôler les journaux
    Rejouer la séquence opérateur

Provoquer le cas dégradé 8
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT10_REQ_015 SSS_FCT10_REQ_062
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Contrôler les journaux 9
    Documentation    @requirements: ${exigences_cas_9}
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
