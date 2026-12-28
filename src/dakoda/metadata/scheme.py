from __future__ import annotations

import warnings
import io
import json
from dataclasses import dataclass, field, fields, is_dataclass, asdict
from decimal import Decimal
from enum import Enum
from typing import List, Optional, Union, Any, Tuple, Iterator, get_origin, get_args, get_type_hints
from dataclasses import is_dataclass, fields
import sys
import polars as pl
from xsdata.formats.dataclass.context import XmlContext
from xsdata.formats.dataclass.parsers import JsonParser
from xsdata.formats.converter import converter
from xsdata.formats.dataclass.parsers.config import ParserConfig
from xsdata.models.datatype import XmlDate, XmlPeriod
from xsdata.exceptions import ConverterWarning
from xsdata.utils.dates import validate_date

from dakoda.uima import T_META
from dakoda.metadata.enum_converter import register_fast_enum_converter
from dakoda.metadata.constants import (
    LanguageCode,
    LanguageGroup,
    LanguageNameDe,
    LanguageNameEn,
    CountryType,
    CountryTypeOrNa,
    DkdTrgLang,
    CoarseCefrLevel,
    CorpusAvailabilityType,
    CorpusGroup,
    DakodaProjectDuration,
    DataProductionSetting,
    DataProductionSettingConceptualMode,
    DataProductionSettingMode,
    DkdContributor,
    DkdInstitution,
    DkdProjectHead,
    DkdProjectName,
    DkdProjectType,
    EducationalStage,
    FormalityType,
    Gender,
    InteractionTypes,
    L1Constellation,
    LangStatus,
    LearnerAgeRange,
    LearnerTaskType,
    NaString,
    PossibilitiesForComparisons,
    ProficiencyAssessmentMethod,
    ProficiencyAssignmentMethod,
    ProficiencyAssignmentMethodType,
    ProficiencyLevel,
    RhetoricalFunctions,
    StorageUnit,
    StudyDesign,
    TaskStimulusType,
    TopicType,
    TrgLangInputType,
    WordOrderType,
    CustomJSONEncoder,
)

warnings.filterwarnings("ignore", category=ConverterWarning)

@dataclass
class Annotation:
    """
    :ivar annotation_automatic: Was the annotation process fully
        automatic? An equivalent field in LC-meta is
        `annotation_automatic`.
    :ivar annotation_corrected: Was the automatic annotation subject to
        further correction?  An equivalent field in LC-meta is
        `annotation_corrected`.
    :ivar annotation_documentation: Plain text description of annotation
        or link to documentation An equivalent field in LC-meta is
        `annotation_documentation`.
    :ivar annotation_evaluation: Was the annotation evaluated? An
        equivalent field in LC-meta is `annotation_evaluation`.
    :ivar annotation_tool: Name of tool used for annotation An
        equivalent field in LC-meta is `annotation_tool`.
    :ivar annotation_toolVersion: Version of tool used for annotation An
        equivalent field in LC-meta is `annotation_tool_version`.
    :ivar annotation_modelVersion: Version of a trained statistical
        model or parameter set for use with the annotation tool. LC-meta
        has no related field.
    :ivar annotation_type: Specification of an annotation type(s) such
        as lemma , POS, etc. that are provided by the tool in question.
        An equivalent field in LC-meta is `annotation_type`.
    """

    annotation_automatic: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_corrected: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_documentation: Optional[object] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    annotation_evaluation: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_note: List[str] = field(
        default_factory=lambda: [NaString.NOT_AVAILABLE],
        metadata={
            "type": "Element",
            "min_occurs": 1,
        }
    )
    annotation_tool: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_toolVersion: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_modelVersion: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation_type: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )


@dataclass
class CorpusAdministrative:
    """
    :ivar corpus_admin_acronym: Corpus acronym. An equivalent field in
        LC-meta is `corpus_acronym`.
    :ivar corpus_admin_name: The fully disabbreviated title of the
        corpus. Can occur multiple times for corpora with official names
        in multiple languages. An equivalent field in LC-meta is
        `corpus_name`.
    :ivar corpus_admin_author: Corpus creator. An equivalent field in
        LC-meta is  `corpus_author`.
    :ivar corpus_admin_availability: Licensing terms and conditions for
        corpus. An equivalent field in LC-meta is `corpus_availability`
    :ivar corpus_admin_citationDocument: Information on how excerpts of
        the corpus should be referenced. This field has no counterpart
        in LC-meta .
    :ivar corpus_admin_citeAs: Corpus citation. An equivalent field in
        LC-meta is `corpus_cite_as`.
    :ivar corpus_admin_contactMail: Contact e-mail address . An
        equivalent field in LC-meta is `corpus_contact_mail`.
    :ivar corpus_admin_contributor_dkd: Contributor (DAKODA version).
        LC-meta has the comparable field `corpus_contributor`.
    :ivar corpus_admin_contributor_orig: Contributor (original version).
        LC-meta has the comparable field `corpus_contributor`.
    :ivar corpus_admin_dateOfPublication: Publication year of the source
        version of the corpus. An comparable field name in LC-meta is
        `corpus_date_of_publication`.
    :ivar corpus_admin_documentation:
    :ivar corpus_admin_fileFormat: File format (DAKODA-Version). An
        equivalent field in LC-meta is `corpus_file_format`.
    :ivar corpus_admin_licence: Licence name (DAKODA version).  An
        equivalent field in LC-meta is `corpus_licence`.
    :ivar corpus_admin_licenceFulltext: Licence text (DAKODA version).
        There is no equivalent field in LC-meta.
    :ivar corpus_admin_licenceUrl: Link to licence text. An equivalent
        field in LC-meta is `corpus_licence_url`.
    :ivar corpus_admin_otherVersions: Associated version of the corpus.
        This will often be an earlier release of the corpus. An
        equivalent field in LC-meta is `corpus_other_versions`.
    :ivar corpus_admin_pid_dkd: Persistent identifier (DAKODA version).
        An equivalent field in LC-meta is `corpus_pid`. <xs:appinfo
        xmlns:xs="http://www.w3.org/2001/XMLSchema"><displayname
        xmlns="">PID (DAKODA-Version)</displayname></xs:appinfo>
    :ivar corpus_admin_pid_orig: Persistent Identifier (original
        version). An equivalent field in LC-meta is  `corpus_pid`.
    :ivar corpus_admin_refArticle: Reference article. Such articles
        typically contain an extensive verbal description of the corpus
        and its design. An equivalent field in LC-meta is
        `corpus_ref_article`.
    :ivar corpus_admin_referencesOther: Further important publications
        or links to the corpus . LC-meta has related metadata field
        `corpus_ref_article`.
    :ivar corpus_admin_researchPaper: Further publications (original
        version). An equivalent field in LC-meta is
        corpus_ref_article`.
    :ivar corpus_admin_URL_download: Link to corpus download (original
        version). There is no equivalent field in LC-meta.
    :ivar corpus_admin_URLquery: Link to corpus query (original
        version).
    :ivar corpus_admin_version_orig: Data version on which the DAKODA
        version is based: Version number, PID or download link with
        date. An equivalent field in LC-meta is `corpus_version`.
    """

    corpus_admin_acronym: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_name: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_admin_author: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_admin_availability: Optional[CorpusAvailabilityType] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_citationDocument: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_citeAs: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "min_length": 1,
        },
    )
    corpus_admin_contactMail: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
            "pattern": r"([^@]+@[^\.]+\..+)|(notAvailable)",
        },
    )
    corpus_admin_contributor_dkd: List[DkdContributor] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 11,
            "max_occurs": 11,
        },
    )
    corpus_admin_contributor_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_dateOfPublication: Optional[
        Union[XmlPeriod, XmlDate, str, NaString]
    ] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "pattern": r"\d{4}-\d{2}",
        },
    )
    corpus_admin_documentation: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_admin_fileFormat: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_admin_licence: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_licenceFulltext: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_licenceUrl: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_otherVersions: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_pid_dkd: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_pid_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_admin_refArticle: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_referencesOther: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_researchPaper: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_URL_download: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_URLquery: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_admin_version_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class CorpusDesign:
    """
    :ivar corpus_design_description: A short description of the corpus.
        An equivalent field in LC-meta is `corpus_description` in LC-
        meta.
    :ivar corpus_design_designType: Design of data collection/study
        design. An equivalent field in LC-meta `corpus_longitudinal`.
    :ivar corpus_design_group: Affiliation of the corpus to a corpus
        group. An equivalent field in LC-meta is `corpus_related`.
    :ivar corpus_design_isComparableDataIncluded: Does the corpus
        include comparison data? An equivalent field in LC-meta is
        `corpus_comparable_data_included`.
    :ivar corpus_design_l1Languages: L1 language(s). An equivalent field
        in LC-meta is `corpus_L1_language`.
    :ivar corpus_design_l1Type: L1 constellation. If all participants
        share one L1: mono; if there are multiple L1s: multi . There is
        no eqivalent field in LC-meta.
    :ivar corpus_design_size: Storage requirement in KB, MB, GB, TB or
        PB. An equivalent field in LC-meta is  `corpus_size`.
    :ivar corpus_design_targetLanguage: Target languages of the complete
        corpus. An equivalent field in LC-meta is
        `corpus_target_language`.
    :ivar corpus_design_targetLanguageType: Target languages of the
        complete corpus. If only German is the target language, this is
        coded as mono. When there are other target languages in addition
        to German , this is coded as multi.
    :ivar corpus_design_timeOfDataCollection: The year or span of years
        during which the corpus was created. An equivalent field in LC-
        meta is `corpus_time_of_data_collection`.
    """

    class Meta:
        name = "Corpus_Design"

    corpus_design_description: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "min_length": 1,
        },
    )
    corpus_design_designType: Optional[StudyDesign] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_design_group: Optional[CorpusGroup] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    corpus_design_isComparableDataIncluded: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_design_l1Languages: List[LanguageNameDe] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_design_l1Type: List[L1Constellation] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_design_size: Optional["CorpusDesign.CorpusDesignSize"] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_design_targetLanguage: List[DkdTrgLang] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_design_targetLanguageType: List[L1Constellation] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_design_timeOfDataCollection: Optional[Union[XmlPeriod, str, NaString]] = (
        field(
            default=None,
            metadata={
                "type": "Element",
                "required": True,
                "pattern": r"\d{4}-\d{4}",
            },
        )
    )

    @dataclass
    class CorpusDesignSize:
        value: Optional[Decimal] = field(
            default=None,
            metadata={
                "required": True,
            },
        )
        unit: Optional[StorageUnit] = field(
            default=None,
            metadata={
                "type": "Attribute",
            },
        )


@dataclass
class CorpusProficiency:
    """
    :ivar corpus_proficiency_assignmentMethod: The method of proficiency
        level assignment used for the corpus . An equivalent field in
        LC-meta is `corpus_proficiency_assignment_method`.
    :ivar corpus_proficiency_isAssignmentAvailable: specification of
        whether the corpus contains proficiency scores for individual
        learner/L1 speakers or texts. A related field in LC-meta is
        `corpus_proficiency_assignment_available`.
    :ivar corpus_proficiency_learner_AssignmentInstrument: Name of test
        instrument used to evaluate learners’ proficiency. CMSCL has
        matching field
        `corpus_learner_proficiency_assignment_instrument`.
    :ivar corpus_proficiency_levelMax: proficiency levels; if only
        approximately known, enter the maximum value here. A related
        field in LC-meta is `corpus_proficiency_level`.
    :ivar corpus_proficiency_levelMin: proficiency levels; if only
        approximately known, enter the minimum value here. An equivalent
        field in LC-meta is `corpus_proficiency_level`.
    :ivar corpus_proficiency_textAssignmentInstrument: Name of
        instrument used to evaluate texts’ proficiency. A related field
        in LC-meta is `corpus_text_proficiency_assignment_instrument`.
    :ivar corpus_proficiency_textAutomaticAssignmentInstrument:
        Specification of the automatic instrument used to assess the
        profiency of a text. A related field in LC-meta is
        `corpus_text_proficiency_assignment_instrument`.
    """

    class Meta:
        name = "Corpus_Proficiency"

    corpus_proficiency_assignmentMethod: ProficiencyAssignmentMethod = field(
        default=ProficiencyAssignmentMethod.NONE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_proficiency_isAssignmentAvailable: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_proficiency_learner_AssignmentInstrument: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_proficiency_levelMax: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_proficiency_levelMin: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_proficiency_textAssignmentInstrument: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_proficiency_textAutomaticAssignmentInstrument: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class CorpusProject:
    """
    :ivar corpus_project_contact_orig: Contact e-mail address of the
        source project (original version). LC-meta has a matching field
        `corpus_contact_mail`.
    :ivar corpus_project_duration_dkd: Duration of the project (DAKODA)
    :ivar corpus_project_duration_orig: Duration of the project
        (original version)
    :ivar corpus_project_head_dkd: One of the PIs of the Dakoda project.
    :ivar corpus_project_head_orig: Head(s) of the creation project
        (original version).
    :ivar corpus_project_institution_dkd: One of the institutions
        responsible for creating the DAKODA version of the corpus. A
        comparable field in LC-meta is `corpus_publisher`. <xs:appinfo
        xmlns:xs="http://www.w3.org/2001/XMLSchema"><displayname
        xmlns="">Einrichtungen von DAKODA</displayname></xs:appinfo>
    :ivar corpus_project_institution_orig: Institutions responsible for
        creating the source version of the corpus. If corpus resulted
        from Phd or other thesis, the relevant institution is the
        degree-conferring one. A comparable field in LC-meta is
        `corpus_publisher`.
    :ivar corpus_project_name_dkd: Name of the project (DAKODA version)
    :ivar corpus_project_name_orig: Name of related research project.
    :ivar corpus_project_type_dkd: Type of project (DAKODA)
    :ivar corpus_project_type_orig: Type of project: Funding type and
        project number of the funding organisation (original version)
    :ivar corpus_project_URL_dkd: Link to related research project. A
        related variable in LC-meta is
        `corpus_related_research_project_URL`
    :ivar corpus_project_URL_orig: Link to related research project. A
        related variable in LC-meta is
        `corpus_related_research_project_URL`
    """

    class Meta:
        name = "Corpus_Project"

    corpus_project_contact_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "pattern": r"([^@]+@[^\.]+\..+)|(notAvailable)",
        },
    )
    corpus_project_duration_dkd: Optional[DakodaProjectDuration] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_project_duration_orig: Optional[Union[XmlPeriod, str, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "pattern": r"\d{4}-\d{4}",
        },
    )
    corpus_project_head_dkd: List[DkdProjectHead] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 2,
            "max_occurs": 2,
        },
    )
    corpus_project_head_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_project_institution_dkd: List[DkdInstitution] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_project_institution_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_project_name_dkd: Optional[DkdProjectName] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_project_name_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    corpus_project_type_dkd: DkdProjectType = field(
        init=False,
        default=DkdProjectType.BUNDESMINISTERIUM_F_R_BILDUNG_UND_FORSCHUNG_BMBF,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_project_type_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_project_URL_dkd: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    corpus_project_URL_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )


@dataclass
class CorpusSubcorpus:
    """
    :ivar corpus_subcorpus_signet: Identifier of the (sub)corpus in the
        DAKODA repository.
    :ivar corpus_subcorpus_sizeLearners: The number of learners
        represented in the subcorpus. An equivalent field in LC-meta is
        `corpus_size_learners`.
    :ivar corpus_subcorpus_sizeTexts: The number of texts in the
        subcorpus. A related field in LC-meta is `corpus_size_texts`.
    :ivar corpus_subcorpus_sizeTokens: The number of tokens in the
        subcorpus. A related field in LC-meta is `corpus_size_tokens`.
    :ivar corpus_subcorpus_targetLanguage: Specification of the target
        language in a subcorpus as a value followig ISO 639-3. A related
        field in LC-meta is `corpus_target_language`.
    """

    class Meta:
        name = "Corpus_Subcorpus"

    corpus_subcorpus_signet: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_subcorpus_sizeLearners: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_subcorpus_sizeTexts: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_subcorpus_sizeTokens: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    corpus_subcorpus_targetLanguage: List[DkdTrgLang] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    corpus_subcorpus_size: CorpusSubCorpusSize = field(
        default=None,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )

@dataclass
class CorpusSubCorpusSize:
    class Meta:
        name = "Corpus_Subcorpus_Size"
    value: str = field(
        default="-1",
        metadata={
            "type": "Element",
            "min_occurs": 1,
        }
    )
    unit: str = field(
        default="KB",
        metadata={
            "type": "Element",
        }
    )



@dataclass
class InteractionBlock:
    """
    :ivar task_interaction_conceptualMode: Conceptual orality
        (immediacy) or conceptual literacy (distance) according to Koch
        and Oesterreicher's model of "Nähe und Distanz" . An equivalent
        field in LC-meta is `situation_medium`.
    :ivar task_interaction_ExpectedRhetoricalFunctions: The
        communicative purpose. An equivalent field in LC-meta is
        `XXX`.`situation_purpose`.
    :ivar task_interaction_formality: Formality level of the task.
        Related fields in LC-meta are  `situation_mode` and
        `corpus_mode`.
    :ivar task_interaction_mode: Corpus modality. Related fields in LC-
        meta are `corpus_mode` and `situation_mode`.
    :ivar task_interaction_participantsL1L2Interaction: Type of
        interaction. There is no related field in LC-meta.
    :ivar task_interaction_participants: Number of speakers. An
        equivalent field in LC-meta is `corpus_single_or_multi_author`.
    :ivar task_interaction_type: Register. An equivalent field in LC-
        meta is `situation_register`.
    """

    class Meta:
        name = "Interaction_Block"

    task_interaction_conceptualMode: List[DataProductionSettingConceptualMode] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_interaction_ExpectedRhetoricalFunctions: List[RhetoricalFunctions] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_interaction_formality: FormalityType = field(
        default=FormalityType.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_interaction_mode: List[DataProductionSettingMode] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_interaction_participantsL1L2Interaction: Optional[InteractionTypes] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    task_interaction_participants: List[Union[int, str, NaString]] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
            "pattern": r"\d{1,2}-\d{1,2}",
        },
    )
    task_interaction_type: LearnerTaskType = field(
        default=LearnerTaskType.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class LanguageExposure:
    """
    :ivar learner_language_exposure_onset: Age of Onset. Related field
        in CMSCL are `learner_target_language_onset` and
        `learner_L"_language_onset`.
    :ivar learner_language_exposure_onset_group: Age bracket within
        which the start of acquisition for the language in question
        falls. There is no related field in CMSCL.
    :ivar learner_language_exposure_durationOfInstruction: Number of
        years of instruction of a foreign or second language. Not
        applicable to L1-instruction. A related field in CMSCL is
        `learner_target_language_learning_context` .
    :ivar learner_language_exposure_durationOfUse: Number of years in
        which learner used German (any form of learning or contact
        time). In cases, where the language in question is an L1, this
        value can be equated to the person's age at the time of text
        producton. A related field in CMSCL is
        `learner_target_language_learning_context` .
    :ivar learner_language_exposure_input: Type of input through which
        the learner came into contact with the language. A related field
        in CMSCL is `learner_target_language_learning_context`.
    :ivar learner_language_exposure_institution: Type of institution in
        which the learner learnt the language . There is a related field
        `months_spent_target_language_environment` in CMSCL.
    :ivar learner_language_exposure_monthsSpentEnvironment: Cumulative
        time (in months) spent in an environment where the L2 is spoken.
        A related field in CMSCL are
        `learner_L2_months_spent_L2_environment` and
        `months_spent_target_language_environment` .
    :ivar learner_language_exposure_learningContext: Learning context of
        target language from onset to current age. There is no related
        field in LC-meta.
    :ivar learner_language_exposure_placeAcquisition: Place where
        learner mainly has learnt German (specified as a country or
        territory according to ISO 3166-ALPHA-3). A related field in
        CMSCL is `learner_target_language_learning_context`.
    :ivar learner_language_exposure_wasInEnvironment: Was the learner/L1
        speaker in a country/region where the target language is spoken
        at the time of data collection? A related field in CMSCL is
        `learner_target_language_environment`.
    :ivar learner_language_WasInstructed: Was the learner/L1 speaker in
        an instructed learning context at the time of data collection? A
        related field in CMSCL is `learner_target_language_instructed`.
    """

    class Meta:
        name = "Language_Exposure"

    learner_language_exposure_onset: Optional[Union[int, float, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "min_exclusive": 0,
        },
    )
    learner_language_exposure_onset_group: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_exposure_durationOfInstruction: Optional[
        Union[int, float, NaString]
    ] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "min_exclusive": 0,
        },
    )
    learner_language_exposure_durationOfUse: Optional[Union[int, float, NaString]] = (
        field(
            default=None,
            metadata={
                "type": "Element",
                "required": True,
                "min_exclusive": 0,
            },
        )
    )
    learner_language_exposure_input: Optional[TrgLangInputType] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_exposure_institution: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    learner_language_exposure_monthsSpentEnvironment: Optional[
        Union[int, float, NaString]
    ] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
            "min_exclusive": 0,
        },
    )
    learner_language_exposure_learningContext: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_exposure_placeAcquisition: Optional[CountryTypeOrNa] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_exposure_wasInEnvironment: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    # todo: valid values?
    learner_language_exposure_wasInstructed: str = field(
        default="notApplicable",
        metadata={
            "type": "Element",
            "required": True,
        }
    )
    learner_language_WasInstructed: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class LearnerLanguageProficiency:
    """
    :ivar learner_language_proficiency_score: learner/L1 speaker
        proficiency (not harmonised across DAKODA corpora) A related
        field in LC-meta is `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_cefrMax: Learners'  maximal level
        of language proficiency (CEFR). A related field in LC-meta is
        `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_cefrMin: Learners' minimal level
        of language proficiency (CEFR). A related field in LC-meta is
        `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_cTestCefrMax: Maximum level of
        CEFR-related c-tests. A related field in LC-meta is
        `learner_target_language_proficiency_CEFR_conversion`.
    :ivar learner_language_proficiency_cTestCefrMin: Minimum level of
        CEFR-related c-tests. A related field in LC-meta is
        `learner_target_language_proficiency_CEFR_conversion`.
    :ivar learner_language_proficiency_cTestLevelDetail: Detailed c-test
        level. An equivalent field in LC-meta is
        `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_cTestPercent: c-test result in
        per cent. A related field in LC-meta is
        `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_cTestType: Name of the c-test .
        An equivalent field in LC-meta is
        `corpus_learner_proficiency_assignment_instrument`.
    :ivar learner_language_proficiency_estimateMax: Approximate
        indication of the speaker's language competence; if possible,
        based on GeR-related text assessment; if not, based on C-test
        result or duration of use (0-2 years = A2, 2-5 years = B2, &gt;5
        years = C2. If the level cannot be specified precisely, the
        upper limit of the estimated competence is given here. A related
        field in LC-meta is `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_estimateMin: Approximate
        indication of the speaker's language competence; if possible,
        based on GeR-related text assessment; if not, based on C-test
        result or duration of use (0-2 years = A2, 2-5 years = B2, &gt;5
        years = C2. If the level cannot be specified precisely, the
        lower limit of the estimated competence is given here. .A
        related field in LC-meta is
        `learner_target_language_proficiency`.
    :ivar learner_language_proficiency_selfAssessment: Self-assessment
        of language skills. An equivalent field in LC-meta is
        `learner_L2_language_proficiency`.
    :ivar learner_language_proficiency_assignmentInstrument: Name of
        instrument used to evaluate learners’ proficiency. An equivalent
        field in LC-meta is
        `corpus_learner_proficiency_assignment_instrument`.
    :ivar learner_language_proficiency_assignmentMethod: How was the
        proficiency of the learner evaluated?  An equivalent field in
        LC-meta is `corpus_learner_proficiency_assignment_method`.
    :ivar learner_language_proficiency_documentation: Link to relevant
        documentation on how learners were evaluated. An equivalent
        field in LC-meta is `corpus_learner_proficiency_documentation`.
    """

    class Meta:
        name = "Learner_Language_Proficiency"

    learner_language_proficiency_score: Optional[Union[int, Decimal, str]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cefrMax: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cefrMin: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cTestCefrMax: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cTestCefrMin: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cTestLevelDetail: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_cTestPercent: Optional[Union[Decimal, NaString]] = (
        field(
            default=None,
            metadata={
                "type": "Element",
                "required": True,
                "min_inclusive": Decimal("0"),
                "max_inclusive": Decimal("100"),
            },
        )
    )
    learner_language_proficiency_cTestType: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_estimateMax: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_estimateMin: Optional[ProficiencyLevel] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_selfAssessment: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_assignmentInstrument: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_proficiency_assignmentMethod: List[ProficiencyAssessmentMethod] = (
        field(
            default_factory=list,
            metadata={
                "type": "Element",
                "min_occurs": 1,
            },
        )
    )
    learner_language_proficiency_documentation: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class Lingua:
    name_de: Optional[LanguageNameDe] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    name_en: Optional[LanguageNameEn] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    iso_code_639_3: Optional[LanguageCode] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    group: Optional[LanguageGroup] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class ProductionSetting:
    """
    :ivar production_setting_schoolGrade: School year in which the
        productions were collected. There is no related field in LC-
        meta.
    :ivar productionSetting_educationalStage: Level of education the
        learners are currently in and have not yet completed. An
        equivalent field in LC-meta is `learner_educational_background`.
    :ivar productionSetting_languageTest: If the texts were collected as
        part of an official language test, this represents the full name
        of the language test taken. LC-meta has a related field
        `corpus_language_testing_setting`.
    :ivar productionSetting_languageCourseLevel: Level of the language
        course currently attended. LC-meta has no equivalent field.
    :ivar productionSetting_naturalistic: Specification of the
        elicitation context if outside institutional contexts. Possible
        values include e.g. work, family, friends, leisure. A related
        field in LC-meta is `situation_setting`.
    :ivar productionSetting_collectedInResearchProject: Was the data
        collected as part of a research project?
    :ivar productionSetting_setting: Language production setting. An
        equivalent field in LC-meta is `corpus_production_setting`.
    """

    class Meta:
        name = "Production_Setting"

    production_setting_schoolGrade: Optional[Union[int, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    productionSetting_educationalStage: List[EducationalStage] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    productionSetting_languageTest: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    productionSetting_languageCourseLevel: str = field(
        default="notApplicable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    productionSetting_naturalistic: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    productionSetting_collectedInResearchProject: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    productionSetting_setting: List[DataProductionSetting] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    # todo: values?
    productionSetting_schoolGrade: str = field(
        default="notApplicable",
        metadata={
            "type": "Element",
            "required": True,
        }
    )


@dataclass
class Sociodemographics:
    """
    :ivar learner_socio_birthplace: Place of birth of the speaker. This
        is coded as country or territory. There is no related field in
        CMSCL.
    :ivar learner_socio_country: Country in which the learner spent most
        of his/her childhood. There is a related field in CMSCL,
        `learner_country`.
    :ivar learner_socio_educationalBackground: Highest level of
        education attained by the learner. There is a related field in
        LC-meta called `learner_educational_background`.
    :ivar learner_socio_gender: Learner/L1 speaker gender. An equivalent
        field in LC-meta is `learner_gender`.
    :ivar learner_socio_majorSubject: (Major) subject at university.
        There is no related field in LC-meta .
    :ivar learner_socio_profession: Occupation. An equivalent field in
        LC-meta is `learner_socioeconomic_status`.
    :ivar learner_socio_schoolGrade: School year in which the text was
        collected. There is no related field in LC-meta .
    """

    learner_socio_ageProduction: int = field(
        default=-1,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_socio_birthplace: CountryType = field(
        default=CountryType.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_socio_country: CountryType = field(
        default=CountryType.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_socio_educationalBackground: EducationalStage = field(
        default=EducationalStage.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_socio_gender: Gender = field(
        default=Gender.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_socio_majorSubject: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    learner_socio_profession: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    learner_socio_schoolGrade: Optional[Union[int, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )

@dataclass
class TargetHypothesis:
    """
    :ivar targetHypothesis_automatic: Was the th generation done fully
        automatically? A related field in LC-meta is
        `annotation_automatic`.
    :ivar targetHypothesis_corrected: Were the automatically generated
        ths subject to further correction?  A related field in LC-meta
        is `annotation_corrected`.
    :ivar targetHypothesis_documentation: Plain text description of TH
        generation process or link to documentation A related field in
        LC-meta is `annotation_documentation`.
    :ivar targetHypothesis_evaluation: Were the automatically generated
        THs evaluated? A related field in LC-meta is
        `annotation_evaluation`.
    :ivar targetHypothesis_tool: Name of tool used for generation of
        THs. A related field in LC-meta is `annotation_tool`.
    :ivar targetHypothesis_toolVersion: Version of tool used for
        generating THs. A related field in LC-meta is
        `annotation_tool_version`.
    """

    class Meta:
        name = "Target_Hypothesis"

    targetHypothesis_automatic: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    targetHypothesis_corrected: Optional[bool] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    targetHypothesis_documentation: Optional[object] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    targetHypothesis_evaluation: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    targetHypothesis_tool: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    targetHypothesis_toolVersion: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class TextAnnotation:
    """
    :ivar text_annotation_borrowed_orig: Does the text contain
        annotations for structures taken from the task prompt? There is
        no related field in LC-meta .
    :ivar text_annotation_hasErrorAnnotation_orig: Is the text error-
        annotated? There is no related field in LC-meta .
    :ivar text_annotation_hasTargetHypotheses: Does the text have a
        target hypothesis or other type of normalisation? There is no
        related field in LC-meta.
    """

    class Meta:
        name = "Text_Annotation"

    text_annotation_borrowed_orig: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_annotation_hasErrorAnnotation_orig: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_annotation_hasTargetHypotheses: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_annotation_hasBorrowedAnnotation_orig: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_annotation_hasTargetHypotheses_orig: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class TextLearner:
    """
    :ivar text_learner_ageProduction: Age at time of text production. An
        equivalent field in LC-meta is `learner_age`.
    :ivar text_learner_ageProductionAggregated: Rough age range at the
        time of the data collection . A related field in LC-meta is
        `learner_age`.
    :ivar text_learner_role: Role of the person in this event . There is
        no related field in LC-meta .
    """

    class Meta:
        name = "Text_Learner"

    text_learner_ageProduction: Union[int, float, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
            "min_exclusive": 0,
        },
    )
    text_learner_ageProductionAggregated: LearnerAgeRange = field(
        default=LearnerAgeRange.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_learner_role: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )


@dataclass
class TextProficiency:
    """
    :ivar text_proficiency_assignmentInstrument: Name of instrument used
        to evaluate a text's proficiency. An equivalent field in LC-meta
        is `corpus_text_proficiency_assignment_instrument`.
    :ivar text_proficiency_assignmentMethod: How were the texts
        evaluated? An equivalent field in LC-meta is
        `corpus_text_proficiency_assignment_method .
    :ivar text_proficiency_cefrMax: Conversion of maximum text
        proficiency score to CEFR. An equivalent field in LC-meta is
        `text_proficiency_CEFR_conversion`.
    :ivar text_proficiency_cefrMin: Conversion of minimum text
        proficiency score to CEFR. An equivalent field in LC-meta is
        `text_proficiency_CEFR_conversion`.
    :ivar text_proficiency_cefrAutomMax: Automatically generated level
        based on CEFR; maximum value of the result. A related field in
        LC-meta is `text_proficiency`.
    :ivar text_proficiency_cefrAutomMin: Automatically generated level
        based on CEFR; minimum value of the result. A related field in
        LC-meta is `text_proficiency`.
    :ivar text_proficiency_documentation: Link to relevant documentation
        on how texts were evaluated (descriptors, rubric, etc.).An
        equivalent field in LC-meta is
        `corpus_text_proficiency_documentation`.
    :ivar text_proficiency_official_languageTestingScore: Results of the
        official language test (score for the text; not global score
        which should be recorded at the level of the learner/L1 speaker
        metadata). An equivalent field in LC-meta is
        `text_official_language_testing_score`.
    :ivar text_proficiency_score: Proficiency score or level for the
        text (not harmonised across DAKODA corpora). An equivalent field
        in LC-meta is `text_proficiency`.
    """

    class Meta:
        name = "Text_Proficiency"

    text_proficiency_assignmentInstrument: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_assignmentMethod: ProficiencyAssignmentMethodType = field(
        default=ProficiencyAssignmentMethodType.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_cefrMax: CoarseCefrLevel = field(
        default=CoarseCefrLevel.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_cefrMin: CoarseCefrLevel = field(
        default=CoarseCefrLevel.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_cefrAutomMax: ProficiencyLevel = field(
        default=ProficiencyLevel.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_cefrAutomMin: ProficiencyLevel = field(
        default=ProficiencyLevel.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_documentation: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_officialLanguageTestingScore: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_proficiency_score: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class Annotator:
    """
    :ivar annotator_id: Unique identifier for manual annotator A related
        field in LC-meta is `annotator_id`.
    :ivar annotator_L1: Annotator L1.  An equivalent field in LC-meta is
        `annotator_L1`.
    :ivar annotator_L2: Annotator L2.  An equivalent field in LC-meta is
        `annotator_L2`.
    :ivar annotator_note: Any comments regarding the annotator. An
        equivalent field in LC-meta is `annotator_note`.
    :ivar annotator_targetLanguageCompetence: Annotator target language
        competence . An equivalent field in LC-meta is
        `annotator_target_language_competence`.
    :ivar annotator_type: Annotator experience. An equivalent field in
        LC-meta is `annotator_type`.
    """

    annotator_id: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotator_L1: Optional[Lingua] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotator_L2: Optional[Lingua] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotator_note: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotator_targetLanguageCompetence: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotator_type: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class Corpus:
    """
    :ivar administrative: Administrative information about the corpus.
    :ivar design: Information about the corpus design.
    :ivar proficiency: Information about the corpus proficiency.
    :ivar project: Information about the project from which the corpus
        originated.
    :ivar subcorpus: Information about a subcorpus of the corpus.
    """

    administrative: Optional[CorpusAdministrative] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    design: Optional[CorpusDesign] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    proficiency: Optional[CorpusProficiency] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    project: Optional[CorpusProject] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    subcorpus: Optional[CorpusSubcorpus] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation: CorpusAnnotation = field(
        default=None,
        metadata={
            "type": "Element",
            "required": False,
        }
    )

@dataclass
class CorpusAnnotation:
    corpus_annotation_hasBorrowedAnnotation_orig: bool = field(
        default=False,
        metadata={
            "type": "Element",
            "required": True,
        }
    )
    corpus_annotation_hasErrorAnnotation_orig: bool = field(
        default=False,
        metadata={
            "type": "Element",
            "required": True,
        }
    )
    corpus_annotation_hasTargetHypotheses_orig: bool = field(
        default=False,
        metadata={
            "type": "Element",
            "required": True,
        }
    )

@dataclass
class LanguageOfSpeaker:
    """
    :ivar learner_language_iso639_3: Depending on the context, this
        represents information about the Learner's L1, their L2 and/or
        the target language.
    :ivar learner_language_status: What status does the language have
        for the learner? There is no single equivalent field in LC-meta.
    :ivar learner_language_IsTarget: Is there a text for the language in
        the corpus?
    :ivar learner_language_dominantWordOrder: Word order types of L2
        according to WALS
    :ivar learner_language_group: language genus according to WALS
    :ivar learner_language_isSpokenHome: Is the language(s) spoken at
        home
    :ivar learner_language_isSpokenSchool: Is the language(s) spoken in
        school
    :ivar learner_language_parentL1: Parent L1(s)
    :ivar exposure:
    :ivar proficiency:
    """

    class Meta:
        name = "Language_Of_Speaker"

    learner_language_iso639_3: Optional[Lingua] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_status: List[LangStatus] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    learner_language_IsTarget: Optional[Union[bool, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_dominantWordOrder: List[WordOrderType] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
            "max_occurs": 2,
        },
    )
    learner_language_group: Optional[LanguageGroup] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_isSpokenHome: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_language_isSpokenSchool: List[Union[bool, NaString]] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    learner_language_parentL1: Optional[LanguageCode] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    exposure: Optional[LanguageExposure] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    proficiency: Optional[LearnerLanguageProficiency] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )


@dataclass
class TaskBlock:
    """
    :ivar task_id: Unique identifier for the language situation. An
        equivalent field in LC-meta is `situation_id`.
    :ivar task_id_orig: The ID of the task within the source corpus. An
        equivalent field in LC-meta is `situation_id`.
    :ivar task_title: The title of the task. There is no related field
        in LC-meta.
    :ivar task_comparison: Possibility of comparing tasks and time
        points. There is no related field in LC-meta .
    :ivar task_description: Short description of the task. A related
        field in LC-meta is  `task_instructions`.
    :ivar task_descriptionDetailed: Further descriptions with source
        reference. A related field in LC-meta is `task_instructions`.
    :ivar task_durationMinutes: Task duration in minutes.  An equivalent
        field in LC-meta is `task_duration_minutes`.
    :ivar task_instructions: Wording of the task. A related field in LC-
        meta is `task_instructions`.
    :ivar task_isDurationLimited: Was the task timed or not? A related
        field in LC-meta is `task_duration`.
    :ivar task_levelMax: CEFR level of the task;  if only approximately
        known, enter the maximum value here. There is no related field
        in LC-meta .
    :ivar task_levelMin: CEFR level of the task; if only approximately
        known, enter the minimum value here. There is no related field
        in LC-meta .
    :ivar task_assessed: Was the task part of an exam or any other type
        of language assessment settings (informal or for obtaining a
        certificate)? A related field in LC-meta is `task_assessed`.
    :ivar task_officialLanguageTest: Is the task taken as part of an
        official assignment? A related field in LC-meta is
        `task_assessed`.
    :ivar task_officialLanguageTestSpecific: Official language test from
        which the task originates. There is no related field in LC-meta
        .
    :ivar task_options: Were learners able to choose between different
        tasks? There is no related field in LC-meta .
    :ivar task_stimulusOffered: Does the task include material as a
        stimulus for solving the task (e.g. diagram, article, etc.)?
        There is no related field in LC-meta .
    :ivar task_stimulusType: Categorisation of the stimulus material.
        There is no related field in LC-meta .
    :ivar interaction:
    """

    class Meta:
        name = "Task_Block"

    task_id: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_id_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_title: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_comparison: List[PossibilitiesForComparisons] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_comparison_otherCorpora: str = field(
        default="notAvailable", # todo: check
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_description: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_descriptionDetailed: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_durationMinutes: Union[int, str, NaString] = field(
        default=NaString.NOT_APPLICABLE,
        metadata={
            "type": "Element",
            "required": True,
            "pattern": r"\d{1,3}-\d{1,3}",
        },
    )
    task_instructions: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_isDurationLimited: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_levelMax: List[ProficiencyLevel] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_levelMin: List[ProficiencyLevel] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    task_assessed: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_officialLanguageTest: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_officialLanguageTestSpecific: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_options: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_stimulusOffered: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task_stimulusType: List[TaskStimulusType] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    interaction: Optional[InteractionBlock] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class TextProperties:
    """
    :ivar text_file: Shared ID for files related to the same learner
        production (copies of handwritten texts in pdf, transcriptions,
        sound files, videos, etc.).  An equivalent field in LC-meta is
        `text_file.
    :ivar text_id: Unique identifier for the text. A related field in
        LC-meta is `text_id`.
    :ivar text_ID_orig: Unique identifier(s) for the text (original
        version). A related field in LC-meta is `text_id`.
    :ivar text_language: Language. An eqivalent field in LC-meta is
        `text_language`.
    :ivar text_longitudinalOrder: Number that reflects a particular
        iteration in case the text was collected as part of a sequence
        of longitudinally collected data. There is no related field in
        LC-meta .
    :ivar text_timeOfCreation: Time of creation. An equivalent field in
        LC-meta is `text_time_of_creation`.
    :ivar text_tokenCount: Number of tokens in the text. An equivalent
        field in LC-meta is `text_token_count`.
    :ivar text_clauseCount: Number of sentences. There is no related
        field in LC-meta .
    :ivar text_topicAutom: Automatically assigned topic of the text . An
        equivalent field in LC-meta is `situation_topic_domain`.
    :ivar text_note: Any comments on the text and its origins. An
        equivalent field in LC-meta is `text_note`.
    :ivar learner:
    :ivar proficiency:
    :ivar annotation:
    """

    class Meta:
        name = "Text_Properties"

    text_file: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_id: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_ID_orig: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_language: Optional[Lingua] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_longitudinalOrder: Optional[Union[int, NaString]] = field(
        default=None,
        metadata={
            "type": "Element",
        },
    )
    text_timeOfCreation: Union[XmlPeriod, str, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
            "pattern": r"\d{4}-\d{4}",
        },
    )
    text_tokenCount: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_clauseCount: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text_topicAutom: List[TopicType] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    text_note: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner: Optional[TextLearner] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    proficiency: Optional[TextProficiency] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    annotation: Optional[TextAnnotation] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )


@dataclass
class Learner:
    """
    :ivar learner_id: Participant ID assigned by the DAKODA project. A
        related field in CMSCL is `learner_id`.
    :ivar learner_id_orig: Participant ID assigned by the source
        project. A related field in CMSCL is `learner_id`.
    :ivar learner_lCount: Number of languages spoken including L1. There
        is no related field in CMSCL .
    :ivar learner_multipleL1: Does the learner have more than one L1? A
        related field in CMSCL is `learner_L1`.
    :ivar learner_textCount: Number of existing texts from this person.
        There is no related field in CMSCL .
    :ivar learner_note: Any comments regarding this learner/L1 speaker.
        An equivalent field in LC-meta is `learner_note`.
    :ivar sociodemographic:
    :ivar language:
    """

    learner_id: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_id_orig: List[str] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )
    learner_lCount: Union[int, float, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
            "min_exclusive": 0,
        },
    )
    learner_multipleL1: Union[bool, NaString] = field(
        default=NaString.NOT_AVAILABLE,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_textCount: Optional[int] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner_note: str = field(
        default="notAvailable",
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    sociodemographic: Optional[Sociodemographics] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    language: List[LanguageOfSpeaker] = field(
        default_factory=list,
        metadata={
            "type": "Element",
            "min_occurs": 1,
        },
    )


@dataclass
class DocumentType:
    class Meta:
        name = "Document_Type"

    corpus: Optional[Corpus] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    production_setting: Optional[ProductionSetting] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    task: Optional[TaskBlock] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    learner: Optional[Learner] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    text: Optional[TextProperties] = field(
        default=None,
        metadata={
            "type": "Element",
            "required": True,
        },
    )
    target_hypothesis: List[TargetHypothesis] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    annotation: List[Annotation] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )
    annotator: List[Annotator] = field(
        default_factory=list,
        metadata={
            "type": "Element",
        },
    )


def _traverse_dataclass_fields(obj: Any) -> Iterator[Tuple[str, Any]]:
    """
    Recursively traverse a dataclass object and yield all field names and values.

    This function walks through a dataclass instance and its nested dataclass fields,
    yielding tuples of (field_name, field_value) for all non-None leaf values.
    It handles nested dataclasses, lists/tuples of dataclasses, and dictionaries
    containing dataclasses.

    Args:
        obj: The dataclass instance to traverse. Must be a dataclass object.
        depth: Current recursion depth (used for tracking, not for limiting).
               Defaults to 0.

    Yields:
        Tuple[str, Any]: A tuple containing the field name and its value.
                        For primitive values, yields (field_name, field_value).
                        For items in lists/tuples, yields (field_name, item).
                        For dictionary items, yields (key, value).

    Warning:
        This function may cause infinite recursion if the dataclass contains
        circular references, as the circular reference detection is not
        currently implemented.
    """
    if not is_dataclass(obj):
        raise TypeError(f"Object of type {type(obj)} is not a dataclass.")

    for field in fields(obj):
        field_value = getattr(obj, field.name)

        if field_value is None:
            continue
        elif is_dataclass(field_value):
            yield from _traverse_dataclass_fields(field_value)
        elif isinstance(field_value, XmlDate):
            # XmlDate is a NamedTuple, but a single value and not a sequence
            yield (field.name, field_value)
        elif isinstance(field_value, (list, tuple)):
            for i, item in enumerate(field_value):
                if is_dataclass(item):
                    yield from _traverse_dataclass_fields(item)
                else:
                    if isinstance(item, Enum):
                        item = item.value
                    yield (field.name, item)
        elif isinstance(field_value, dict):
            for key, value in field_value.items():
                if is_dataclass(value):
                    yield from _traverse_dataclass_fields(value)
                else:
                    if isinstance(value, Enum):
                        value = value.value
                    yield (key, value)
        else:
            if isinstance(field_value, Enum):
                field_value = field_value.value
            yield (field.name, field_value)

def period_converter(value):
    # str() because JSON may contain plain numbers, e.g. a year as 2018
    return XmlPeriod(str(value))


def date_converter(value):
    """Deserialize an XmlDate from an ISO string or from its JSON list form.

    Up to version 0.2, to_json_string() wrote dates as
    [year, month, day, offset], and existing caches still contain such lists.
    Without this converter, reading them silently falls through to str.
    """
    if isinstance(value, (list, tuple)):
        if len(value) not in (3, 4) or not all(isinstance(v, int) for v in value[:3]):
            raise ValueError(f"Not a valid date: {value!r}")
        validate_date(*value[:3])
        return XmlDate(*value)
    return XmlDate.from_string(value)


def _json_dict(items):
    """Build a dict for asdict(), with dates as ISO strings.

    This cannot be done in CustomJSONEncoder: XmlDate is a NamedTuple, which
    json always writes as a list, without asking the encoder.
    """
    return {k: str(v) if isinstance(v, XmlDate) else v for k, v in items}


converter.register_converter(XmlPeriod, period_converter)
converter.register_converter(XmlDate, date_converter)
register_fast_enum_converter()

@dataclass
class MetaData(DocumentType):
    """Structured metadata container for Dakoda documents.
    """
    _json_parser = JsonParser(context=XmlContext(), config=ParserConfig())

    @classmethod
    def from_json_string(cls, json_string):
        """Create MetaData instance from JSON string.

        Args:
            json_string: JSON string containing metadata.

        Returns:
            MetaData instance parsed from the JSON string.
        """
        return cls._json_parser.parse(io.StringIO(json_string), cls)

    @classmethod
    def from_json_file(cls, filepath):
        """Create MetaData instance from JSON file.

        Args:
            filepath: Path to JSON file containing metadata.

        Returns:
            MetaData instance loaded from the file.
        """
        with open(filepath) as f:
            return cls._json_parser.parse(f, cls)

    @classmethod
    def from_cas(cls, cas):
        """Extract MetaData from CAS metadata annotation.

        Searches for metadata annotation in the CAS and parses
        it as JSON to create a MetaData instance.

        Args:
            cas: CAS object containing structured metadata annotation.

        Returns:
            MetaData instance extracted from CAS.

        Raises:
            ValueError: If no structured metadata found in the CAS.
        """
        for meta in cas.select(T_META):
            if meta.get("key") == "structured_metadata":
                return cls.from_json_string(meta.get("value"))

        raise ValueError("No structured metadata found in the Document.")

    class Meta:
        name = "document"

    def iter_flat(self) -> Iterator[Tuple[str, Any]]:
        """Iterate over flattened metadata fields.

        Traverses nested dataclass fields and yields flat key-value pairs
        suitable for search indexing.

        Returns:
            Iterator of (field_name, value) tuples for all metadata fields.
        """
        return _traverse_dataclass_fields(self)

    def print_schema_tree(self, max_depth: int | None = None) -> None:
        """Print metadata schema structure to console.

        Traverses the dataclass schema by type hints (not instance values) and prints
        a tree of field names. Handles Optional/Union, containers, and ForwardRefs.
        """

        def _unwrap_type(t):
            """Unwrap Optional[T] (Union[T, None]) if there is exactly one non-None type."""
            origin = get_origin(t)
            if origin is Union:
                args = [a for a in get_args(t) if a is not type(None)]
                if len(args) == 1:
                    return args[0]
            return t

        def _child_dataclasses(t):
            """Yield dataclass types nested inside t (container, union, etc.)."""
            t = _unwrap_type(t)

            if is_dataclass(t):
                yield t
                return

            origin = get_origin(t)
            if origin is None:
                return

            # list/set/frozenset[T]
            if origin in (list, set, frozenset):
                args = get_args(t)
                if args:
                    elem = _unwrap_type(args[0])
                    if is_dataclass(elem):
                        yield elem
                return

            # tuple[T1, T2, ...]
            if origin is tuple:
                for a in get_args(t):
                    a = _unwrap_type(a)
                    if is_dataclass(a):
                        yield a
                return

            # dict[K, V] -> recurse into value type
            if origin is dict:
                args = get_args(t)
                if len(args) == 2:
                    val = _unwrap_type(args[1])
                    if is_dataclass(val):
                        yield val
                return

            # Union[T1, T2, ...] -> recurse into all dataclass members
            if origin is Union:
                for a in get_args(t):
                    a = _unwrap_type(a)
                    if is_dataclass(a):
                        yield a
                return

        def _print_schema_recursive(cls: type, depth: int = 0, visited: set[type] | None = None) -> None:
            if visited is None:
                visited = set()

            # Begrenzung der Tiefe (Nodes auf max_depth noch ausgeben, aber nicht tiefer gehen)
            if max_depth is not None and depth >= max_depth:
                return

            if not is_dataclass(cls):
                return

            # ForwardRefs/Strings in echte Typen auflösen
            try:
                type_hints = get_type_hints(
                    cls,
                    globalns=sys.modules[cls.__module__].__dict__,
                    localns=None,
                    include_extras=False,
                )
            except Exception:
                # Fallback: notfalls die rohen Annotationen verwenden
                type_hints = {f.name: f.type for f in fields(cls)}

            indent = "  " * depth
            # indent = "#" * (depth + 2) + " "

            for f in fields(cls):
                t = type_hints.get(f.name, f.type)
                t = _unwrap_type(t)

                # Feldname immer ausgeben
                print(f"{indent}{f.name}")

                # Danach in Kinder-Dataclasses absteigen
                for child in _child_dataclasses(t):
                    # Zyklen vermeiden (global, damit gleiche Typen nicht endlos wiederholt werden)
                    if child not in visited:
                        visited.add(child)
                        _print_schema_recursive(child, depth + 1, visited)

        _print_schema_recursive(self.__class__)

    def to_records(self, idx: int | None = None):
        """Convert metadata to list of record dictionaries.

        Creates a list of dictionaries, with each metadata field as a separate record.

        Args:
            idx: Optional document index to include in records.

        Returns:
            List of dictionaries with idx, field, and value keys.
        """
        entries = []
        for key, value in self.iter_flat():
            entries.append(
                {
                    "idx": idx,
                    "field": key,
                    "value": value,
                }
            )
        return entries

    def to_json_string(self):
        """Serialize metadata to JSON string.

        Uses CustomJSON encoder to handle complex data types.

        Returns:
            JSON string representation of the metadata.

        See Also:
            dakoda.metadata.CustomJSONEncoder.
        """
        return json.dumps(asdict(self, dict_factory=_json_dict), cls=CustomJSONEncoder)
